import requests
import validators

SHORTEN_LINK_URL = 'https://clc.li/api/url/add'
CLICKS_URL = 'https://clc.li/api/urls?limit=2&page=1&order=date'

def count_clicks(token, link):

    headers = {
        'Authorization': f'Bearer {token}',
        'Content-Type': 'application/json'
    }

    response = requests.get(CLICKS_URL, headers=headers, timeout=30)
    response_body = validators.parse_clc_response(response)

    if response_body:
        urls = response_body.get('data',{}).get('urls',[])
        for url in urls:
            if url.get('shorturl', 0) == link:
                clicks_count = url.get('clicks', 0)
                return clicks_count
        print('По введенному ключу авторизации такой адрес не найден')

    else:
        return
    
def user_choice() -> int:
    while True:
        try:
            choice = input(
                '1. Узнать количество кликов по ссылке\n'
                '2. Сократить ссылку\n'
                '3. Выход\n\n'
                'Сделайте выбор: '
            )
            choice = int(choice)
        except ValueError:
            print('Вам нужно ввести число')
            continue

        if choice in range(1, 4):
            return choice
        else:
            print('Такого варианта нет')

def shorten_link(token, url):

    if not validators.check_url(url):
        return

    headers = {
        'Authorization': f'Bearer {token}',
        'Content-Type': 'application/json'
    }

    payload = {
        'url': url
    }

    try:
        response = requests.post(
            SHORTEN_LINK_URL, 
            headers=headers, 
            json=payload, 
            timeout=30
        )

        response_body = validators.parse_clc_response(response)
        if response_body is None:
            return
        short_url = response_body.get('shorturl')
        if short_url is None:
            print('Не удалось получить сокращённую ссылку от сервера')
            return
        return short_url

    except (requests.ConnectionError, requests.Timeout):
        print(f"Произошла ошибка подключения по адресу [{SHORTEN_LINK_URL}]")
        return

def main():
    choice = user_choice()
    if choice == 3:
        return

    token = input('Введите API-ключ: ')
    if not validators.validate_token(token):
        return

    if choice == 1:
        url = input('Введите сокращенный адрес сайта: ')
        if not validators.check_url(url):
            return
        else:
            clicks = count_clicks(token, url)
            if clicks is not None:
                print(f'Количество кликов: {clicks}')
            else:
                return

    elif choice == 2:
        url = input('Введите адрес сайта для сокращения: ')
        short_url = shorten_link(token, url)
        if short_url:
            print(short_url)


if __name__ == "__main__":
    main()



