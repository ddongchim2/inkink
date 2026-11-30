import os, json, re, sqlite3, asyncio
from pathlib import Path
from aiohttp import web
ROOT=Path(__file__).parent
DB=sqlite3.connect(os.environ.get('DRAW_DB',str(ROOT/'rooms.sqlite3')))
DB.execute('CREATE TABLE IF NOT EXISTS strokes(room TEXT,id TEXT PRIMARY KEY, data TEXT)'); DB.commit()
rooms={}; locks={}
async def index(req): return web.FileResponse(ROOT/'index.html')
async def socket(req):
 room=req.match_info['room']
 if not re.fullmatch(r'[a-zA-Z0-9_-]{8,80}',room): raise web.HTTPBadRequest()
 ws=web.WebSocketResponse(max_msg_size=2**20,heartbeat=25); await ws.prepare(req)
 peers=rooms.setdefault(room,set()); lock=locks.setdefault(room,asyncio.Lock())
 async def broadcast(obj,exclude=None):
  for p in list(peers):
   if p is not exclude:
    try: await p.send_json(obj)
    except Exception: peers.discard(p)
 async with lock:
  await ws.send_json({'type':'init','strokes':[json.loads(r[0]) for r in DB.execute('SELECT data FROM strokes WHERE room=? ORDER BY rowid',(room,))]}); peers.add(ws); await broadcast({'type':'count','count':len(peers)})
 try:
  async for msg in ws:
   if msg.type!=web.WSMsgType.TEXT: continue
   try:
    d=json.loads(msg.data); t=d.get('type'); s=d.get('stroke',{}); sid=s.get('id') if t in ('preview','stroke') else d.get('id')
    if not isinstance(sid,str) or len(sid)>100: continue
    async with lock:
     if t in ('preview','stroke'):
      if not isinstance(s.get('points'),list) or len(s['points'])>15000: continue
      if t=='stroke':
       DB.execute('INSERT OR IGNORE INTO strokes VALUES(?,?,?)',(room,sid,json.dumps(s))); DB.commit()
      await broadcast(d,ws)
     elif t=='undo':
      DB.execute('DELETE FROM strokes WHERE room=? AND id=?',(room,sid)); DB.commit(); await broadcast(d,ws)
   except (ValueError,TypeError,AttributeError): continue
 finally:
  peers.discard(ws); await broadcast({'type':'count','count':len(peers)})
 return ws
app=web.Application(); app.router.add_get('/',index); app.router.add_get('/ws/{room}',socket)
web.run_app(app,host='0.0.0.0',port=int(os.environ.get('PORT',8080)))
