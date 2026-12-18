const API = import.meta.env.VITE_API_URL || 'http://localhost:8000';
async function call(path, options={}) {
  const r = await fetch(`${API}${path}`, {headers:{'Content-Type':'application/json',...(options.headers||{})},...options});
  const data = await r.json().catch(()=>({detail:'Unexpected server response'}));
  if(!r.ok) throw new Error(data.detail || 'Request failed');
  return data;
}
export const api = {
  generate: body => call('/api/generate',{method:'POST',body:JSON.stringify(body)}),
  panel: (id,prompt) => call(`/api/panels/${id}/generate`,{method:'POST',body:JSON.stringify({prompt})}),
  save: (project,project_id=null) => call('/api/projects',{method:'POST',body:JSON.stringify({project,project_id})}),
  projects: () => call('/api/projects'),
  get: id => call(`/api/projects/${id}`),
  pdf: id => `${API}/api/projects/${id}/pdf`,
  image: path => path?.startsWith('http') ? path : `${API}${path||''}`
};
