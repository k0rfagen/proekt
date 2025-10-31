from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse, JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles

import time
import aiohttp
import datetime
import aiofiles


app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")

start_time = int(time.time() * 1000)

@app.get('/uptime')
async def get_uptime():
    current_time = int(time.time() * 1000)
    return current_time - start_time

@app.get('/wiki')
async def search_wiki(src: str):
    return RedirectResponse(f'https://ru.wikipedia.org/w/index.php?go=%D0%9F%D0%B5%D1%80%D0%B5%D0%B9%D1%82%D0%B8&search={src}&title=%D0%A1%D0%BB%D1%83%D0%B6%D0%B5%D0%B1%D0%BD%D0%B0%D1%8F%3A%D0%9F%D0%BE%D0%B8%D1%81%D0%BA&ns0=1')

    
@app.get('/anime/{anime_id}')
async def get_anime_info(anime_id: int):
    api_url = f'https://api.jikan.moe/v4/anime/{anime_id}'
    
    async with aiohttp.ClientSession() as session:
        async with session.get(api_url, timeout=5.0) as response: 
            response.raise_for_status()
            data = await response.json()
            anime_data = data.get('data')
            title = anime_data.get('title')
            score = anime_data.get('score')
            
            return JSONResponse(content={'title': title, 'score': score})

        
@app.post('/create_log')
async def create_log_entry(request: Request):
    log_time = datetime.datetime.now().isoformat()
    headers = dict(request.headers)
    body = await request.body()
    if body:
        decoded_body = body.decode('utf-8')
    else:
        decoded_body = 'нет тела запроса'

    log_entry = (f'[{log_time}] Headers: {headers}, Body: {decoded_body}\n')

    async with aiofiles.open('logs.txt', mode='a', encoding='utf-8') as f:
        await f.write(log_entry)
    return {'message': 'хапись успешно добавлена'}

@app.get('/page')
async def get_page():
    return HTMLResponse('''
    <!DOCTYPE html>
    <html>
    <head>
        <title>mainpage </title>
    </head>
    <body>
        <h1>Huy</h1>
        <p>Это тестовая страница с подключенным CSS файлом</p>
        <img src='/static/photo.jpg' alt='mops' width='300'>
        <h1>&#128123</h1>
    </body>
    </html>
    ''')