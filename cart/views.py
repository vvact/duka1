from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import Cart, CartItem
from .serializers import CartSerializer, CartItemSerializer

class CartViewSet(viewsets.ViewSet):
    def get_cart(self, request):
        """
        Retrieve the cart for the current user or guest session.
        - For authenticated users, get or create a cart linked to the user.
        - For guests, get or create a cart linked to the session_key.
        """
        if request.user.is_authenticated:
            cart, _ = Cart.objects.get_or_create(user=request.user)
        else:
            session_key = request.session.session_key
            if not session_key:
                request.session.create()
                session_key = request.session.session_key
            cart, _ = Cart.objects.get_or_create(session_key=session_key)
        return cart

    def list(self, request):
        """
        GET /cart/
        Return the current cart including all items, total price, and total quantity.
        """
        cart = self.get_cart(request)
        serializer = CartSerializer(cart)
        return Response(serializer.data)

    @action(detail=False, methods=['post'])
    def add_item(self, request):
        """
        POST /cart/add_item/
        Add a product (and optional variant) to the cart with a specified quantity.
        Uses CartItemSerializer to handle validation and creation.
        """
        cart = self.get_cart(request)
        data = request.data.copy()

        serializer = CartItemSerializer(data=data, context={'cart': cart})
        if serializer.is_valid():
            serializer.save()
            return Response(CartSerializer(cart).data, status=status.HTTP_201_CREATED)
        else:
            print("Serializer errors on add_item:", serializer.errors)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['post'])
    def update_item(self, request):
        """
        POST /cart/update_item/
        Update the quantity of a specific cart item identified by product_id and variant_id.
        """
        cart = self.get_cart(request)
        product_id = request.data.get('product_id')
        variant_id = request.data.get('variant_id')
        quantity = request.data.get('quantity')

        # Debug: print current cart items and input
        cart_items = CartItem.objects.filter(cart=cart).values('id', 'product_id', 'variant_id', 'quantity')
        print("Current Cart Items:", list(cart_items))
        print(f"Received update request: product_id={product_id}, variant_id={variant_id}, quantity={quantity}")

        if product_id is None or quantity is None:
            return Response(
                {'error': 'product_id and quantity are required'}, 
                status=status.HTTP_400_BAD_REQUEST
            )

        filters = {
            'cart': cart,
            'product_id': product_id,
        }
        if variant_id is not None:
            filters['variant_id'] = variant_id
        else:
            filters['variant__isnull'] = True

        try:
            item = CartItem.objects.get(**filters)
        except CartItem.DoesNotExist:
            print(f"CartItem not found with filters: {filters}")
            return Response({'error': 'Item not found in cart'}, status=status.HTTP_404_NOT_FOUND)

        serializer = CartItemSerializer(
            item,
            data={
                'quantity': quantity,
                'product_id': item.product.id,
                'variant_id': item.variant.id if item.variant else None,
            },
            partial=True,
            context={'cart': cart}
        )
        if serializer.is_valid():
            serializer.save()
            return Response(CartSerializer(cart).data)
        else:
            print("Serializer errors on update_item:", serializer.errors)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['post'])
    def remove_item(self, request):
        """
        POST /cart/remove_item/
        Remove a cart item identified by product_id and variant_id from the cart.
        """
        cart = self.get_cart(request)
        product_id = request.data.get('product_id')
        variant_id = request.data.get('variant_id')

        filters = {
            'cart': cart,
            'product_id': product_id,
        }
        if variant_id is not None:
            filters['variant_id'] = variant_id
        else:
            filters['variant__isnull'] = True

        try:
            item = CartItem.objects.get(**filters)
            item.delete()
            return Response(CartSerializer(cart).data)
        except CartItem.DoesNotExist:
            return Response({'error': 'Item not found'}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=False, methods=['post'])
    def clear(self, request):
        """
        POST /cart/clear/
        Clear all items from the current cart.
        """
        cart = self.get_cart(request)
        cart.items.all().delete()
        return Response(CartSerializer(cart).data)
