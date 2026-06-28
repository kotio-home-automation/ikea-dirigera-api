# Kotio HTTP API for ikea dirigera

Built with python 3, dirigera and fastapi.

Works as a adapter in front of ikea dirigera hub.

## Running instructions

Setup wit your choise of python environment. I've used standard [venv](https://docs.python.org/3/library/venv.html)
```sh
python -m venv test_venv
source test_venv/bin/activate
pip install -r requirements.txt
```

### Configuration files

These files need to be created in order to communicate with the dirigera hub.

File *dirigera-ip* contains IP address or hostname of your dirigera hub.

File *dirigera-token* contains the JWT token that you can obtain following [these instructions](https://github.com/Leggin/dirigera/blob/29374d54c51621bbb71a26057fb4678c58ce7da9/README.md).

### Development environment

```sh
fastapi dev dirigera_http_api.py
```

### Production environment

 ```sh
fastapi run dirigera_http_api.py
```

### Running tests

```sh
source python_venv/bin/activate
pytest tests/
```
