from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from .models import RearingSchedule
from .serializers import RearingScheduleSerializer


class RearingScheduleListCreateView(generics.ListCreateAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = RearingScheduleSerializer

    def get_queryset(self):
        return RearingSchedule.objects.filter(
            farmer=self.request.user
        ).order_by('-created_at')

    def perform_create(self, serializer):
        serializer.save(farmer=self.request.user)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return Response({
            'message': 'Rearing batch created successfully!',
            'batch': serializer.data
        }, status=status.HTTP_201_CREATED)


class RearingScheduleDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = RearingScheduleSerializer

    def get_queryset(self):
        return RearingSchedule.objects.filter(
            farmer=self.request.user
        )

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(
            instance, data=request.data, partial=partial
        )
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response({
            'message': 'Batch updated successfully!',
            'batch': serializer.data
        })

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        batch_name = instance.batch_name
        self.perform_destroy(instance)
        return Response({
            'message': f'Batch "{batch_name}" deleted successfully!'
        }, status=status.HTTP_200_OK)


class UpdateStageView(APIView):
    permission_classes = (IsAuthenticated,)

    def patch(self, request, pk):
        try:
            batch = RearingSchedule.objects.get(
                pk=pk, farmer=request.user
            )
        except RearingSchedule.DoesNotExist:
            return Response(
                {'error': 'Batch not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        new_stage = request.data.get('current_stage')
        if not new_stage:
            return Response(
                {'error': 'Please provide current_stage'},
                status=status.HTTP_400_BAD_REQUEST
            )

        valid_stages = [s[0] for s in RearingSchedule.STAGE_CHOICES]
        if new_stage not in valid_stages:
            return Response({
                'error': f'Invalid stage. Choose from: {valid_stages}'
            }, status=status.HTTP_400_BAD_REQUEST)

        batch.current_stage = new_stage
        batch.save()

        return Response({
            'message': f'Stage updated to {new_stage}!',
            'batch_name': batch.batch_name,
            'current_stage': batch.current_stage,
        })


class FarmDashboardView(APIView):
    permission_classes = (IsAuthenticated,)

    def get(self, request):
        batches = RearingSchedule.objects.filter(
            farmer=request.user
        )
        total     = batches.count()
        active    = batches.exclude(current_stage='harvested').count()
        harvested = batches.filter(current_stage='harvested').count()
        spinning  = batches.filter(current_stage='spinning').count()

        stage_summary = {}
        for stage, label in RearingSchedule.STAGE_CHOICES:
            count = batches.filter(current_stage=stage).count()
            if count > 0:
                stage_summary[label] = count

        return Response({
            'farmer': request.user.username,
            'farm_summary': {
                'total_batches':     total,
                'active_batches':    active,
                'harvested_batches': harvested,
                'spinning_batches':  spinning,
            },
            'stage_summary': stage_summary,
            'recent_batches': RearingScheduleSerializer(
                batches.order_by('-created_at')[:5],
                many=True
            ).data
        })