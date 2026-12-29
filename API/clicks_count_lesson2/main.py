from urllib.parse import urlparse

import requests

import constants
import validators


def count_clicks(headers, link) -> int | None:

    params = {'short': link}

    try:
        response = requests.get(
            constants.CLICKS_URL,
            headers=headers,
            params=params,
            timeout=constants.REQUEST_TIMEOUT,
        )

        response_body = validators.parse_clc_response(response)

        if response_body:
            clicks_count = response_body.get('data', {}).get('clicks')
            return clicks_count

    except (requests.ConnectionError, requests.Timeout):
        print(
            f'Произошла ошибка подключения по адресу [{constants.CLICKS_URL}]'
        )
        return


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


def is_bitlink(url, response) -> bool:
    hostname = urlparse(url).hostname
    return all([response.is_redirect, hostname == 'clc.li'])


def main() -> None:
    choice = user_choice()
    if choice == 0:
        return

    token = input('Введите API-ключ: ')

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

    automatic = choice == 3
    if automatic:
        choice = 1 if is_bitlink(url, response) else 2

    if choice == 1:
        clicks = count_clicks(headers, url)
        if clicks is not None:
            print(f'Количество кликов: {clicks}')

    elif choice == 2:
        short_url = shorten_link(headers, url)
        if short_url:
            if automatic:
                prefix = 'Вы ввели полную ссылку и она была сокращена: '
            else:
                prefix = ''
            print(f'{prefix}{short_url}')


if __name__ == '__main__':
    main()
