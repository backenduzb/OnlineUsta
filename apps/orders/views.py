from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.generics import ListCreateAPIView, RetrieveAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import UserType

from .models import Order, OrderStatus
from .permissions import CanViewOrder, IsClient, IsMaster
from .serializers import OrderAcceptSerializer, OrderCreateSerializer, OrderSerializer
from .services import accept_order, cancel_order, complete_order, start_order


class OrderListCreateView(ListCreateAPIView):
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.request.method == "POST":
            return OrderCreateSerializer
        return OrderSerializer

    def get_permissions(self):
        if self.request.method == "POST":
            return [IsAuthenticated(), IsClient()]
        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        qs = (
            Order.objects.select_related(
                "client", "master", "profession", "region", "city"
            )
            .prefetch_related("status_history")
            .order_by("-created_at")
        )
        if user.user_type == UserType.CLIENT:
            return qs.filter(client=user)
        if user.user_type == UserType.MASTER:
            return qs.filter(
                Q(master=user)
                | Q(
                    master__isnull=True,
                    status__in=[OrderStatus.CREATED, OrderStatus.OFFERED],
                )
            )
        return qs.none()

    def perform_create(self, serializer):
        serializer.save(client=self.request.user, status=OrderStatus.CREATED)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        order = serializer.instance
        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)


class OrderDetailView(RetrieveAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated, CanViewOrder]

    def get_queryset(self):
        return Order.objects.select_related(
            "client", "master", "profession", "region", "city"
        ).prefetch_related("status_history")


class OrderAcceptView(APIView):
    permission_classes = [IsAuthenticated, IsMaster]

    def post(self, request, pk):
        order = get_object_or_404(Order, pk=pk)
        serializer = OrderAcceptSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order = accept_order(order, request.user, serializer.validated_data.get("price_agreed"))
        return Response(OrderSerializer(order).data)


class OrderStartView(APIView):
    permission_classes = [IsAuthenticated, IsMaster]

    def post(self, request, pk):
        order = get_object_or_404(Order, pk=pk)
        order = start_order(order, request.user)
        return Response(OrderSerializer(order).data)


class OrderCompleteView(APIView):
    permission_classes = [IsAuthenticated, IsMaster]

    def post(self, request, pk):
        order = get_object_or_404(Order, pk=pk)
        order = complete_order(order, request.user)
        return Response(OrderSerializer(order).data)


class OrderCancelView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        order = get_object_or_404(Order, pk=pk)
        order = cancel_order(order, request.user)
        return Response(OrderSerializer(order).data)
