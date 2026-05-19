import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from apps.drivers.models import DriverProfile
from apps.rides.models import Ride
from core.utils import haversine


class DriverLocationConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.driver_id = self.scope["url_route"]["kwargs"]["driver_id"]
        self.user = self.scope.get("user")

        if not self.user or self.user.role != "DRIVER":
            await self.close()
            return

        if str(self.user.id) != self.driver_id:
            await self.close()
            return

        self.group_name = f"driver_{self.driver_id}"
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive(self, text_data):
        data = json.loads(text_data)
        lat = data.get("lat")
        lng = data.get("lng")
        heading = data.get("heading", 0)
        speed = data.get("speed", 0)

        await self._update_location(lat, lng, heading, speed)

        ride = await self._get_active_ride()
        if ride:
            await self.channel_layer.group_send(
                f"ride_{ride.id}",
                {
                    "type": "driver_location",
                    "lat": lat,
                    "lng": lng,
                    "heading": heading,
                    "speed": speed,
                    "driver_id": self.driver_id,
                },
            )

    @database_sync_to_async
    def _update_location(self, lat, lng, heading, speed):
        DriverProfile.objects.filter(user_id=self.driver_id).update(
            current_lat=lat, current_lng=lng, heading=heading, speed=speed,
        )

    @database_sync_to_async
    def _get_active_ride(self):
        return Ride.objects.filter(
            driver_id=self.driver_id,
            status__in=["ACCEPTED", "DRIVER_ARRIVED", "IN_PROGRESS"],
        ).first()

    async def driver_location(self, event):
        await self.send(text_data=json.dumps(event))


class RideTrackingConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.ride_id = self.scope["url_route"]["kwargs"]["ride_id"]
        self.user = self.scope.get("user")

        if not self.user:
            await self.close()
            return

        ride = await self._get_ride()
        if not ride or str(ride.rider_id) != str(self.user.id):
            await self.close()
            return

        self.group_name = f"ride_{self.ride_id}"
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive(self, text_data):
        pass

    async def driver_location(self, event):
        ride = await self._get_ride()
        eta = 0
        if ride and event.get("lat") and ride.pickup_lat:
            d = haversine(
                event["lat"], event["lng"],
                ride.pickup_lat, ride.pickup_lng,
            )
            eta = int((d / 30) * 3600)
        await self.send(text_data=json.dumps({
            "type": "DRIVER_LOCATION",
            "lat": event.get("lat"),
            "lng": event.get("lng"),
            "heading": event.get("heading", 0),
            "speed": event.get("speed", 0),
            "eta_seconds": eta,
        }))

    @database_sync_to_async
    def _get_ride(self):
        try:
            return Ride.objects.get(id=self.ride_id)
        except Ride.DoesNotExist:
            return None


class RideEventsConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.ride_id = self.scope["url_route"]["kwargs"]["ride_id"]
        self.user = self.scope.get("user")

        if not self.user:
            await self.close()
            return

        ride = await self._get_ride()
        if not ride or (str(ride.rider_id) != str(self.user.id) and str(ride.driver_id) != str(self.user.id)):
            await self.close()
            return

        self.group_name = f"ride_events_{self.ride_id}"
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive(self, text_data):
        pass

    async def ride_event(self, event):
        await self.send(text_data=json.dumps(event))

    @database_sync_to_async
    def _get_ride(self):
        try:
            return Ride.objects.get(id=self.ride_id)
        except Ride.DoesNotExist:
            return None
