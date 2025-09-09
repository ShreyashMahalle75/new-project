
const API = (window.location.hostname === 'localhost') ? 'http://127.0.0.1:5000' : window.location.origin;

async function request(path, opts={}){
  const res = await fetch(API + path, Object.assign({headers:{'Content-Type':'application/json'}}, opts));
  return res.json();
}

function el(tag, props={}, ...children){
  const node = document.createElement(tag);
  Object.entries(props).forEach(([k,v])=> node[k]=v);
  children.forEach(c=> node.appendChild(typeof c==='string'?document.createTextNode(c):c));
  return node;
}

async function refresh(){
  const list = document.getElementById('tasks');
  list.innerHTML = 'Loading...';
  const data = await request('/tasks');
  list.innerHTML = '';
  data.forEach(t=>{
    const li = el('div', {className:'task', style:'border:1px solid #ccc;padding:8px;margin:6px;'});
    li.appendChild(el('h3', {}, t.title));
    li.appendChild(el('p', {}, t.description || ''));
    const del = el('button', {}, 'Delete');
    del.onclick = async ()=>{ await request('/tasks/'+t.id, {method:'DELETE'}); refresh(); };
    const edit = el('button', {}, 'Edit');
    edit.onclick = async ()=>{
      const newTitle = prompt('New title', t.title);
      if(newTitle!==null) { await request('/tasks/'+t.id, {method:'PUT', body: JSON.stringify({title:newTitle})}); refresh(); }
    };
    const commentsBtn = el('button', {}, 'Comments');
    commentsBtn.onclick = ()=> openComments(t.id, t.title);
    li.appendChild(edit); li.appendChild(del); li.appendChild(commentsBtn);
    list.appendChild(li);
  });
}

async function openComments(taskId, title){
  const div = document.getElementById('comments-area');
  div.innerHTML = '';
  div.appendChild(el('h3', {}, 'Comments for: '+title));
  const comments = await request('/tasks/'+taskId+'/comments');
  const ul = el('div', {});
  comments.forEach(c=>{
    const cdiv = el('div', {style:'border-bottom:1px dashed #ddd;padding:6px;'});
    cdiv.appendChild(el('b', {}, c.author + ': '));
    cdiv.appendChild(el('span', {}, c.body));
    const del = el('button', {}, 'Del');
    del.onclick = async ()=>{ await request('/comments/'+c.id, {method:'DELETE'}); openComments(taskId, title); };
    const ed = el('button', {}, 'Edit');
    ed.onclick = async ()=>{ const b = prompt('Edit comment', c.body); if(b!==null){ await request('/comments/'+c.id, {method:'PUT', body: JSON.stringify({body: b})}); openComments(taskId, title);} };
    cdiv.appendChild(ed); cdiv.appendChild(del);
    ul.appendChild(cdiv);
  });
  const form = el('div', {});
  const name = el('input', {placeholder:'Your name', id:'cname'});
  const body = el('input', {placeholder:'Comment', id:'cbody'});
  const btn = el('button', {}, 'Add comment');
  btn.onclick = async ()=>{
    const a = document.getElementById('cname').value;
    const b = document.getElementById('cbody').value;
    await request('/tasks/'+taskId+'/comments', {method:'POST', body: JSON.stringify({author: a, body: b})});
    openComments(taskId, title);
  };
  form.appendChild(name); form.appendChild(body); form.appendChild(btn);
  div.appendChild(ul); div.appendChild(form);
}

function mount(){
  const root = document.getElementById('root');
  const h = el('h1', {}, 'Tasks (Simplified Frontend)');
  const createBtn = el('button', {}, 'Create Task');
  createBtn.onclick = async ()=>{
    const title = prompt('Title');
    if(!title) return alert('title required');
    const desc = prompt('Description');
    await request('/tasks', {method:'POST', body: JSON.stringify({title, description: desc})});
    refresh();
  };
  const tasks = el('div', {id:'tasks'});
  const comments = el('div', {id:'comments-area', style:'margin-top:12px;'});
  root.appendChild(h); root.appendChild(createBtn); root.appendChild(tasks); root.appendChild(comments);
  refresh();
}

mount();
