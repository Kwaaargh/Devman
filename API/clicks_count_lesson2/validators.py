import requests

import constants


def check_url(url) -> requests.Response | None:
    try:
        response = requests.get(
            url,
            timeout=constants.REQUEST_TIMEOUT,
            allow_redirects=False,
        )
        if response.status_code in (404, 410):
            print(f'Страница по адресу [{url}] не найдена или удалена.')
            return
        return response
    except (requests.ConnectionError, requests.Timeout):
        print(f'Произошла ошибка подключения по адресу [{url}]')
        return
    except requests.exceptions.MissingSchema:
        print(
            f'Неверный URL-адрес [{url}]: схема не указана. '
            f'Возможно, вы имели в виду https://{url}'
        )
        return


def parse_clc_response(response) -> dict | None:
    access_denied = response.status_code in [401, 403]
    internal_server_error = response.status_code in range(500, 600)

    if access_denied:
        print('Ваш ключ авторизации недействителен или доступ запрещен')
        return
    if internal_server_error:
        print(
            'Произошла внутренняя ошибка на стороне сервера. Попробуйте позже'
        )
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


def validate_token(headers) -> bool:
    try:
        response = requests.get(
            constants.ACCOUNT_URL,
            headers=headers,
            timeout=constants.REQUEST_TIMEOUT,
        )
        response_body = parse_clc_response(response)
        return response_body is not None
    except (requests.ConnectionError, requests.Timeout):
        print(
            f'Произошла ошибка подключения по адресу [{constants.ACCOUNT_URL}]'
        )
        return False
