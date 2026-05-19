from rest_framework.renderers import JSONRenderer


class AppRenderer(JSONRenderer):
    def render(self, data, accepted_media_type=None, renderer_context=None):
        response = renderer_context.get("response") if renderer_context else None
        status_code = response.status_code if response else 200

        if data is not None and isinstance(data, dict):
            if "success" in data and "error" in data:
                return super().render(data, accepted_media_type, renderer_context)

        is_success = 200 <= status_code < 300
        if is_success:
            wrapped = {
                "success": True,
                "data": data,
                "message": "OK",
                "meta": {},
            }
        else:
            wrapped = {
                "success": False,
                "error": "ERROR",
                "message": str(data) if data else "An error occurred",
            }
        return super().render(wrapped, accepted_media_type, renderer_context)
