import dirigera
from dataclasses import dataclass
from fastapi import FastAPI, HTTPException
from typing import List
from datetime import datetime


@dataclass
class Light:
    name: str
    level: int
    is_on: bool
    last_seen: datetime
    id: str


@dataclass
class Sensor:
    name: str
    temperature: float | None
    humidity: int | None
    pm25: int | None
    voc: int | None
    co2: int | None
    last_seen: datetime
    id: str


@dataclass
class Magnet:
    name: str
    is_open: bool
    battery: int
    last_seen: datetime
    id: str


@dataclass
class WaterSensor:
    name: str
    has_leak: bool
    battery: int
    last_seen: datetime
    id: str


@dataclass
class LightControlRequest:
    id: str


@dataclass
class BrightnessControlRequest:
    id: str
    level: int


@dataclass
class LightControlResponse:
    success: bool
    message: str
    light_name: str
    is_on: bool


hub_token: str
hub_ip: str


with open('dirigera-token', 'r') as file:
    hub_token = file.read().rstrip()


with open('dirigera-ip', 'r') as file:
    hub_ip = file.read().rstrip()


dirigera_hub = dirigera.Hub(
    hub_token,
    hub_ip
)


def fetch_lights() -> List[Light]:
    lights = dirigera_hub.get_lights()
    my_lights: List[Light] = []

    for light in lights:
        current_light = Light(
            light.attributes.custom_name,
            light.attributes.light_level or 100,
            light.attributes.is_on,
            light.last_seen,
            light.id
        )

        my_lights.append(current_light)

    return my_lights


def fetch_sensors() -> List[Sensor]:
    sensors = dirigera_hub.get_environment_sensors()
    my_sensors: List[Sensor] = []

    for sensor in sensors:

        temperature = None if sensor.attributes.current_temperature is None else round(sensor.attributes.current_temperature, 2)

        current_sensor = Sensor(
            sensor.attributes.custom_name,
            temperature,
            sensor.attributes.current_r_h,
            sensor.attributes.current_p_m25,
            sensor.attributes.voc_index,
            sensor.attributes.current_c_o2,
            sensor.last_seen,
            sensor.id
        )

        my_sensors.append(current_sensor)

    return my_sensors


def fetch_magnets() -> List[Magnet]:
    magnets: List[Magnet] = []

    sensors = dirigera_hub.get_open_close_sensors()

    for sensor in sensors:
        current_magnet = Magnet(
            sensor.attributes.custom_name,
            sensor.attributes.is_open,
            sensor.attributes.battery_percentage or 0,
            sensor.last_seen,
            sensor.id
        )

        magnets.append(current_magnet)

    return magnets


def fetch_water_sensors() -> List[WaterSensor]:
    water_sensors: List[WaterSensor] = []

    sensors = dirigera_hub.get_water_sensors()

    for sensor in sensors:
        current_ws = WaterSensor(
            sensor.attributes.custom_name,
            sensor.attributes.water_leak_detected,
            sensor.attributes.battery_percentage or 0,
            sensor.last_seen,
            sensor.id
        )

        water_sensors.append(current_ws)

    return water_sensors


app = FastAPI()


@app.get('/lights', response_model=List[Light])
def get_lights():
    return fetch_lights()


@app.get('/sensors', response_model=List[Sensor])
def get_sensors():
    return fetch_sensors()


@app.get('/magnets', response_model=List[Magnet])
def get_magnets():
    return fetch_magnets()


@app.get('/water_sensors', response_model=List[WaterSensor])
def get_water_sensors():
    return fetch_water_sensors()


@app.post('/lights/on', response_model=LightControlResponse)
def turn_on_light(request: LightControlRequest):
    try:
        light = dirigera_hub.get_light_by_id(request.id)
        light.set_light(True)

        return LightControlResponse(
            success=True,
            message="Light turned on",
            light_name=light.attributes.custom_name,
            is_on=True
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post('/lights/off', response_model=LightControlResponse)
def turn_off_light(request: LightControlRequest):
    try:
        light = dirigera_hub.get_light_by_id(request.id)
        light.set_light(False)

        return LightControlResponse(
            success=True,
            message="Light turned off",
            light_name=light.attributes.custom_name,
            is_on=False
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post('/lights/brightness', response_model=LightControlResponse)
def set_light_brightness(request: BrightnessControlRequest):
    try:
        light = dirigera_hub.get_light_by_id(request.id)
        light.set_light_level(request.level)

        return LightControlResponse(
            success=True,
            message=f"Light brightness set to {request.level}",
            light_name=light.attributes.custom_name,
            is_on=light.attributes.is_on
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

