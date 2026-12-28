TITLE="TaskFlow"

from fastapi import FastAPI, Request, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path
from pydantic import BaseModel, Field
import os, hmac
app=FastAPI(title=TITLE,version='2.0')
ROOT=Path(__file__).parent
@app.get('/',include_in_schema=False)
def home():return FileResponse(ROOT/'static/index.html')
@app.get('/health')
def health():return {'status':'ok','version':'2.0'}
app.mount('/static',StaticFiles(directory=ROOT/'static'),name='static')
def require_token(request, name):
    token=os.getenv(name,'')
    if not token or not hmac.compare_digest(token,request.headers.get('X-Access-Token','')):raise HTTPException(403,'Server access token is required.')


import sqlite3
from typing import Literal
from datetime import date
from contextlib import contextmanager
DB=os.getenv('TASK_DB','tasks.sqlite3')
class Task(BaseModel):
    title:str=Field(min_length=1,max_length=120)
    assignee:str=Field(default='',max_length=80)
    status:Literal['todo','doing','done']='todo'
    priority:Literal['low','medium','high']='medium'
    due:date|None=None
    description:str=Field(default='',max_length=1500)
@contextmanager
def db():
    c=sqlite3.connect(DB,timeout=5);c.row_factory=sqlite3.Row
    try:
        c.execute("CREATE TABLE IF NOT EXISTS issues(id INTEGER PRIMARY KEY AUTOINCREMENT,title TEXT NOT NULL,assignee TEXT NOT NULL,status TEXT NOT NULL,priority TEXT NOT NULL,due TEXT,description TEXT NOT NULL)")
        yield c;c.commit()
    finally:c.close()
@app.get('/api/tasks')
def tasks(request:Request):
    require_token(request,'TASK_API_KEY')
    with db() as c:return [dict(r) for r in c.execute('SELECT * FROM issues ORDER BY id DESC LIMIT 500')]
@app.post('/api/tasks',status_code=201)
def create(task:Task,request:Request):
    require_token(request,'TASK_API_KEY')
    with db() as c:
        d=task.model_dump(mode='json');r=c.execute('INSERT INTO issues(title,assignee,status,priority,due,description) VALUES(:title,:assignee,:status,:priority,:due,:description)',d);return {'id':r.lastrowid}
@app.put('/api/tasks/{id}')
def update(id:int,task:Task,request:Request):
    require_token(request,'TASK_API_KEY')
    with db() as c:
        if not c.execute('UPDATE issues SET title=:title,assignee=:assignee,status=:status,priority=:priority,due=:due,description=:description WHERE id=:id',{**task.model_dump(mode='json'),'id':id}).rowcount:raise HTTPException(404,'Task not found.')
    return {'ok':True}
@app.delete('/api/tasks/{id}')
def delete(id:int,request:Request):
    require_token(request,'TASK_API_KEY')
    with db() as c:
        if not c.execute('DELETE FROM issues WHERE id=?',(id,)).rowcount:raise HTTPException(404,'Task not found.')
    return {'ok':True}
