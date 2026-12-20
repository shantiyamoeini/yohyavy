
import sqlite3
from datetime import datetime, timedelta
from fastapi import FastAPI
from fastapi.responses import HTMLResponse

app = FastAPI(title="Bale AI Analytics")
DB = "bale_stats.db"


def connect():
    con = sqlite3.connect(DB, timeout=20)
    con.row_factory = sqlite3.Row
    return con

@app.get("/groups")
def groups():
    con = connect()

    rows = con.execute("""
        SELECT
            g.chat_id,
            g.title,
            COALESCE(m.members, 0) AS members,
            COALESCE(a.messages, 0) AS messages
        FROM groups g

        LEFT JOIN (
            SELECT chat_id, COUNT(*) AS members
            FROM group_members
            GROUP BY chat_id
        ) m ON m.chat_id = g.chat_id

        LEFT JOIN (
            SELECT chat_id, SUM(message_count) AS messages
            FROM group_activity
            GROUP BY chat_id
        ) a ON a.chat_id = g.chat_id

        ORDER BY messages DESC
    """).fetchall()

    con.close()
    return [dict(x) for x in rows]


@app.get("/groups/{chat_id}/members")
def members(chat_id: int):
    con = connect()
    rows = con.execute("""
        SELECT
            m.user_id,
            m.name,
            COALESCE(SUM(a.message_count), 0) AS total_messages
        FROM group_members m
        LEFT JOIN group_activity a
        ON a.chat_id = m.chat_id AND a.user_id = m.user_id
        WHERE m.chat_id = ?
        GROUP BY m.user_id
        ORDER BY total_messages DESC
    """, (chat_id,)).fetchall()
    con.close()
    return [dict(x) for x in rows]


@app.get("/groups/{chat_id}/stats")
def stats(chat_id: int):
    con = connect()
    result = con.execute("""
        SELECT
            COUNT(DISTINCT user_id) AS members,
            COALESCE(SUM(message_count), 0) AS messages
        FROM group_activity
        WHERE chat_id = ?
    """, (chat_id,)).fetchone()

    daily = con.execute("""
        SELECT
            date(hour * 3600, 'unixepoch', 'localtime') AS day,
            SUM(message_count) AS messages
        FROM group_activity
        WHERE chat_id = ?
        AND hour >= ?
        GROUP BY day
        ORDER BY day
    """, (
        chat_id,
        int((datetime.now() - timedelta(days=30)).timestamp()) // 3600
    )).fetchall()

    con.close()

    return {
        "members": result["members"],
        "messages": result["messages"],
        "daily": [dict(x) for x in daily]
    }


@app.get("/groups/{chat_id}/members/{user_id}")
def profile(chat_id: int, user_id: int):
    con = connect()

    member = con.execute("""
        SELECT * FROM group_members
        WHERE chat_id = ? AND user_id = ?
    """, (chat_id, user_id)).fetchone()

    if not member:
        con.close()
        return {"error": "Member not found"}

    activity = con.execute("""
        SELECT hour, message_count
        FROM group_activity
        WHERE chat_id = ? AND user_id = ?
        ORDER BY hour
    """, (chat_id, user_id)).fetchall()

    con.close()

    return {
        "member": dict(member),
        "activity": [dict(x) for x in activity],
        "total_messages": sum(x["message_count"] for x in activity)
    }


@app.get("/", response_class=HTMLResponse)
def home():
    return HTML


HTML = r"""
<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Bale AI Analytics</title>
<style>
*{box-sizing:border-box}
body{margin:0;background:#10141e;color:#e8edf7;
font-family:Tahoma,Arial,sans-serif}
header{padding:22px 5%;background:#171e2c;
border-bottom:1px solid #293449}
header h2{margin:0;color:#7bb8ff}
header p{color:#8d9bb1;font-size:12px}
main{max-width:1100px;margin:auto;padding:25px 5%}
.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
.card{background:#1a2231;border:1px solid #2b374a;
border-radius:13px;padding:20px}
.card small{color:#9aa8bd}
.number{font-size:27px;margin-top:12px;color:#8dc5ff}
h3{margin-top:30px}
select,input{background:#1a2231;color:white;border:1px solid #34435a;
padding:12px;border-radius:8px;width:100%;margin:8px 0}
.member{background:#1a2231;border:1px solid #2b374a;
border-radius:10px;padding:15px;margin:9px 0;cursor:pointer}
.member:hover{border-color:#65aaff}
.muted{color:#91a0b5;font-size:12px}
.bar{height:9px;background:#26364e;border-radius:10px;margin-top:9px}
.fill{height:100%;background:#4d9ff0;border-radius:10px}
button{background:#347fc9;color:white;border:0;
padding:10px 16px;border-radius:8px;cursor:pointer}
#chart{display:flex;align-items:end;gap:5px;height:145px;
padding:12px 0;border-bottom:1px solid #34435a}
.day{flex:1;min-width:0;background:#448fd5;
border-radius:4px 4px 0 0;position:relative}
.day:hover:after{content:attr(data-value);position:absolute;
bottom:100%;right:0;background:#111;padding:4px;font-size:10px}
#profile{display:none;background:#202b3d;padding:18px;
border-radius:12px;margin-top:20px}
@media(max-width:600px){.cards{grid-template-columns:1fr}}
</style>
</head>
<body>
<header>
<h2>◈ Bale AI Analytics</h2>
<p>پنل تحلیل آماری گروه‌های بله</p>
</header>
<main>
<h3>نمای کلی</h3>
<div class="cards">
<div class="card"><small>گروه‌های ثبت‌شده</small>
<div class="number" id="groupCount">۰</div></div>
<div class="card"><small>اعضای شناسایی‌شده</small>
<div class="number" id="memberCount">۰</div></div>
<div class="card"><small>پیام‌های ثبت‌شده</small>
<div class="number" id="messageCount">۰</div></div>
</div>

<h3>انتخاب گروه</h3>
<select id="groups" onchange="loadGroup()">
<option value="">در حال دریافت گروه‌ها...</option>
</select>

<div id="groupPanel" style="display:none">
<h3 id="groupTitle">آمار گروه</h3>
<div class="cards">
<div class="card"><small>اعضا</small>
<div class="number" id="gm">۰</div></div>
<div class="card"><small>پیام‌ها</small>
<div class="number" id="gmsg">۰</div></div>
</div>

<h3>فعالیت ۳۰ روز اخیر</h3>
<div id="chart"></div>

<h3>اعضای گروه</h3>
<input id="search" placeholder="جست‌وجوی عضو..."
oninput="renderMembers()">
<div id="memberList"></div>
</div>

<div id="profile">
<button onclick="closeProfile()">بازگشت</button>
<h3 id="profileName"></h3>
<p id="profileCount"></p>
<div id="profileChart"></div>
</div>
</main>

<script>
let currentGroup=null;
let allMembers=[];

async function api(url){
 const r=await fetch(url);
 if(!r.ok) throw new Error("API error");
 return await r.json();
}

async function loadGroups(){
 const groups=await api('/groups');
 const select=document.getElementById('groups');
 select.innerHTML='<option value="">یک گروه انتخاب کن</option>';

 let totalMembers=0,totalMessages=0;

 groups.forEach(g=>{
  totalMembers+=g.members;
  totalMessages+=g.messages;
  const op=document.createElement('option');
  op.value=g.chat_id;
  op.textContent=g.title;
  select.appendChild(op);
 });

 document.getElementById('groupCount').textContent=groups.length;
 document.getElementById('memberCount').textContent=totalMembers;
 document.getElementById('messageCount').textContent=totalMessages;
}

async function loadGroup(){
 currentGroup=document.getElementById('groups').value;
 if(!currentGroup)return;

 document.getElementById('profile').style.display='none';
 document.getElementById('groupPanel').style.display='block';

 const stats=await api('/groups/'+currentGroup+'/stats');
 allMembers=await api('/groups/'+currentGroup+'/members');

 document.getElementById('gm').textContent=stats.members;
 document.getElementById('gmsg').textContent=stats.messages;
 document.getElementById('groupTitle').textContent='آمار گروه';

 const chart=document.getElementById('chart');
 chart.innerHTML='';
 const days=stats.daily;
 const max=Math.max(1,...days.map(x=>x.messages));

 days.forEach(x=>{
  const bar=document.createElement('div');
  bar.className='day';
  bar.style.height=Math.max(3,x.messages/max*100)+'%';
  bar.dataset.value=x.day+' | '+x.messages+' پیام';
  bar.title=bar.dataset.value;
  chart.appendChild(bar);
 });

 renderMembers();
}

function renderMembers(){
 const query=document.getElementById('search').value.toLowerCase();
 const list=document.getElementById('memberList');
 list.innerHTML='';

 allMembers.filter(m=>m.name.toLowerCase().includes(query))
 .forEach(m=>{
  const item=document.createElement('div');
  item.className='member';
  item.innerHTML='<b></b><div class="muted"></div>';
  item.children[0].textContent=m.name;
  item.children[1].textContent=m.total_messages+' پیام ثبت‌شده';
  item.onclick=()=>showProfile(m.user_id);
  list.appendChild(item);
 });
}

async function showProfile(id){
 const p=await api('/groups/'+currentGroup+'/members/'+id);
 document.getElementById('profile').style.display='block';
 document.getElementById('profileName').textContent=p.member.name;
 document.getElementById('profileCount').textContent=
 'مجموع پیام‌های ثبت‌شده: '+p.total_messages;

 const chart=document.getElementById('profileChart');
 chart.innerHTML='';
 const max=Math.max(1,...p.activity.map(x=>x.message_count));

 p.activity.slice(-30).forEach(x=>{
  const bar=document.createElement('div');
  bar.className='day';
  bar.style.display='inline-block';
  bar.style.width='12px';
  bar.style.height=Math.max(3,x.message_count/max*100)+'px';
  bar.title=new Date(x.hour*3600000).toLocaleString()+
  ' | '+x.message_count+' پیام';
  chart.appendChild(bar);
 });
}

function closeProfile(){
 document.getElementById('profile').style.display='none';
}

loadGroups().catch(e=>alert('خطا در دریافت اطلاعات: '+e.message));
</script>
</body>
</html>
"""
