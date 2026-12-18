"""JSON fixtures that keep datetimes to the microsecond.

Django's own json format cuts datetimes and times to milliseconds (DjangoJSONEncoder), so a dumpdata ->
loaddata round trip changes every created_at. The cutover uses this format instead:

    manage.py dumpdata --format json_exact -o dump.json_exact
    manage.py loaddata dump.json_exact
"""
import datetime

from django.core.serializers.json import Deserializer as JsonDeserializer
from django.core.serializers.json import Serializer as JsonSerializer


class Serializer(JsonSerializer):
    def _value_from_field(self, obj, field):
        value = field.value_from_object(obj)
        if isinstance(value, (datetime.datetime, datetime.time)):
            return value.isoformat()
        return super()._value_from_field(obj, field)


Deserializer = JsonDeserializer
