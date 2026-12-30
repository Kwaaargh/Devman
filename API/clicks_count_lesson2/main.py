import os
from urllib.parse import urlparse

import requests
from dotenv import load_dotenv

import constants
import validators


def get_link_info(link, headers) -> dict | None:

    params = {'short': link}

    try:
        response = requests.get(
            constants.CLICKS_URL,
            headers=headers,
            params=params,
            timeout=constants.REQUEST_TIMEOUT,
        )
        return validators.parse_clc_response(response)

    except (requests.ConnectionError, requests.Timeout):
        print(
            f'Произошла ошибка подключения по адресу [{constants.CLICKS_URL}]'
        )
        return


def count_clicks(response_body) -> int | None:

    if response_body:
        clicks_count = response_body.get('data', {}).get('clicks')
        return clicks_count


def user_choice() -> int:
    while True:
        try:
            choice = input(
                '1. Узнать количество кликов по ссылке\n'
                '2. Сократить ссылку\n'
                '3. Проверить ссылку\n'
                '0. Выход\n\n'
                'Сделайте выбор: '
            )
            choice = int(choice)
        except ValueError:
            print('Вам нужно ввести число')
            continue

        if choice in range(4):
            return choice

        print('Такого варианта нет')


def shorten_link(headers, url) -> str | None:

    payload = {'url': url}

    try:
        response = requests.post(
            constants.SHORTEN_LINK_URL,
            headers=headers,
            json=payload,
            timeout=constants.REQUEST_TIMEOUT,
        )

        response_body = validators.parse_clc_response(response)
        if response_body is None:
            return
        short_url = response_body.get('shorturl')
        if not short_url:
            print('Не удалось получить сокращённую ссылку от сервера')
            return
        return short_url

    except (requests.ConnectionError, requests.Timeout):
        print(
            'Произошла ошибка подключения по адресу '
            f'[{constants.SHORTEN_LINK_URL}]'
        )
        return


def is_bitlink(url, headers) -> tuple[bool | None, dict | None]:
    if urlparse(url).hostname != 'clc.li':
        return False, None

    response_body = get_link_info(url, headers)
    if response_body is None:
        return None, None
    short_url = response_body.get('details', {}).get('shorturl')
    return bool(short_url), response_body


def show_clicks(response_body) -> None:
    clicks = count_clicks(response_body)
    if clicks is not None:
        print(f'Количество кликов: {clicks}')


def handle_clicks(url, headers) -> None:
    is_short, response_body = is_bitlink(url, headers)
    if is_short is None:
        return
    if not is_short:
        print('Нужна короткая ссылка для подсчета кликов')
        return

    show_clicks(response_body)


def handle_shortening(url, headers, *, automatic=False) -> None:
    short_url = shorten_link(headers, url)
    if not short_url:
        return

    if automatic:
        print(f'Вы ввели полную ссылку и она была сокращена: {short_url}')
    else:
        print(short_url)


def handle_automatic(url, headers) -> None:
    is_short, response_body = is_bitlink(url, headers)
    if is_short is None:
        return

    if is_short:
        show_clicks(response_body)
    else:
        handle_shortening(url, headers, automatic=True)


def main() -> None:
    load_dotenv()
    choice = user_choice()
    if choice == 0:
        return

    token = os.getenv('TOKEN')
    if not token:
        print('Не указан API-ключ. Проверьте переменную TOKEN в файле .env.')
        return

    headers = {
        'Authorization': f'Bearer {token}',
        'Content-Type': 'application/json',
    }

    if not validators.validate_token(headers):
        return

    url = input('Введите ссылку (URL): ')
    response = validators.check_url(url)
    if response is None:
        return

    if choice == 1:
        handle_clicks(url, headers)
    elif choice == 2:
        handle_shortening(url, headers)
    elif choice == 3:
        handle_automatic(url, headers)


if __name__ == '__main__':
    main()
