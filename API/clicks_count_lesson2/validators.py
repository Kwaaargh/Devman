import requests


def check_url(url) -> bool:
    try:
        response = requests.get(url, timeout=30)
        if response.status_code in (404, 410):
            print(f'Страница по адресу [{url}] не найдена или удалена.')
            return False
        return True
    except (requests.ConnectionError, requests.Timeout):
        print(f"Произошла ошибка подключения по адресу [{url}]")
        return False
    except requests.exceptions.MissingSchema:
        print(
            f'Неверный URL-адрес [{url}]: схема не указана. '
            f'Возможно, вы имели в виду https://{url}'
        )
        return False


def parse_clc_response(response):
    access_denied = response.status_code in [401, 403]
    internal_server_error = response.status_code in range(500, 600)

    if access_denied:
        print('Ваш ключ авторизации недействителен или доступ запрещен')
        return
    if internal_server_error:
        print('Произошла внутренняя ошибка на стороне сервера. Попробуйте позже')
        return
    if not response.ok:
        print(f'Ошибка HTTP {response.status_code}')
        return

    response_body = response.json()
    if int(response_body.get('error', 0)) >= 1:
        message = response_body.get('message', 'Неизвестная ошибка API')
        if message == 'Invalid API key':
            message = 'Ваш ключ авторизации недействителен или доступ запрещен'
        print(message)
        return
    return response_body


def validate_token(token) -> bool:
    ACCOUNT_URL = 'https://clc.li/api/account'
    headers = {'Authorization': f'Bearer {token}'}

    try:
        response = requests.get(ACCOUNT_URL, headers=headers, timeout=30)
        response_body = parse_clc_response(response)
    except (requests.ConnectionError, requests.Timeout):
        print(f'Произошла ошибка подключения по адресу [{ACCOUNT_URL}]')
        return False

    if response_body is None:
        return False
    if response_body.get('error') != 0:
        print('Не удалось подтвердить ключ авторизации')
        return False
    return True
