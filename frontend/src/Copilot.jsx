import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import React, {useState, useRef, useEffect} from 'react';
import {Sparkles, Bot, Send, Plus, Activity, UserRound, Route, Truck, ShieldAlert, CheckCircle2, CircleAlert, LoaderCircle} from 'lucide-react';
import './copilot.css';

const starters=[
  {icon:Truck,label:'Shipment overview',text:'List all available shipments using the shipment agent.'},
  {icon:ShieldAlert,label:'Assess delay risk',text:'Generate a logistics summary and identify high-risk active shipments using the analytics tool.'},
  {icon:Route,label:'Optimize delivery',text:'Calculate the optimized delivery route for SHP-001 using the route planning tool.'},
];
const pretty=s=>String(s||'').replaceAll('_',' ');
export default function Copilot({api,onChanged}){
  const [messages,setMessages]=useState([]),[draft,setDraft]=useState(''),[session,setSession]=useState(null),[busy,setBusy]=useState(false),[error,setError]=useState('');
  const end=useRef(null), pending=useRef(false);
  const [captureMode,setCaptureMode]=useState(false);
  const captureRoot=useRef(null);
  useEffect(()=>{
    if(captureMode){
      captureRoot.current?.querySelectorAll('details.copilot-trace').forEach(d=>{d.open=true});
      captureRoot.current?.scrollIntoView({block:'start',behavior:'instant'});
    }
  },[captureMode]);
  useEffect(()=>{if(!captureMode)end.current?.scrollIntoView({block:'nearest',behavior:'smooth'})},[messages,busy,captureMode]);
  async function send(value){
    const text=value.trim(); if(!text||pending.current)return;
    pending.current=true;setBusy(true);setDraft('');setError('');setMessages(m=>[...m,{role:'user',text}]);
    try{
      const result=await api('/copilot/chat','POST',{message:text,session_id:session});
      setSession(result.session_id);
      setMessages(m=>[...m,{role:'agent',text:result.reply,agents:result.agents||[],trace:result.trace||[]}]);
    }catch(e){setError(e.message)}finally{try{await onChanged()}finally{pending.current=false;setBusy(false)}}
  }
  function reset(){if(pending.current)return;setMessages([]);setSession(null);setError('');setDraft('')}
  return <section ref={captureRoot} className={"copilot-layout"+(captureMode?" capture-mode":"")}>
    <div className="panel copilot-main"><div className="copilot-head"><div className="copilot-brand"><div className="copilot-orb"><Sparkles size={24}/></div><div><h2>SupplyAxis Copilot</h2><p>Agentic logistics intelligence</p></div></div><div className="copilot-head-actions"><button type="button" className="secondary capture-toggle" aria-pressed={captureMode} disabled={busy} onClick={()=>setCaptureMode(v=>!v)}>{captureMode?'Exit screenshot mode':'Screenshot mode'}</button><button className="secondary" disabled={busy} onClick={reset}><Plus size={16}/> New chat</button></div></div>
      <div className="copilot-scroll" role="log" aria-live="polite">
        {!messages.length&&<div className="copilot-welcome"><div className="copilot-orb large"><Sparkles size={34}/></div><h2>How can I help your operations?</h2><p>Ask about shipment records, delivery risks or route plans. Your AI agents can use real application tools.</p><div className="copilot-prompts">{starters.map(({icon:Icon,label,text})=><button key={label} className="copilot-prompt" disabled={busy} onClick={()=>send(text)}><Icon size={20}/><b>{label}</b><small>{text}</small></button>)}</div></div>}
        {messages.map((m,i)=><article key={i} className={'copilot-message '+m.role}><div className="copilot-avatar">{m.role==='user'?<UserRound size={17}/>:<Bot size={19}/>}</div><div className="copilot-bubble"><div className="copilot-name">{m.role==='user'?'You':'SupplyAxis AI'}</div><div className="copilot-text">
{m.role === 'user' ? m.text :
<ReactMarkdown remarkPlugins={[remarkGfm]}
skipHtml disallowedElements={['img', 'a']} unwrapDisallowed>
{m.text}
</ReactMarkdown>}
</div>{m.trace?.length>0&&<details className="copilot-trace" open><summary><Activity size={14}/> Execution trace · {m.trace.length} events</summary>{m.trace.map((e,j)=><div key={j} className="copilot-event">{e.state==='success'?<CheckCircle2 size={15}/>:e.state==='error'?<CircleAlert size={15}/>:<Activity size={15}/>}<div><b>{e.tool}</b><small>{pretty(e.agent)} · {e.state}</small></div></div>)}</details>}</div></article>)}
        {busy&&<div className="copilot-thinking" role="status"><LoaderCircle className="spin" size={18}/> Agents are processing your request…</div>}
        {error&&<div className="alert bad" role="alert">{error}</div>}<div ref={end}/>
      </div>
      <form className="copilot-compose" onSubmit={e=>{e.preventDefault();send(draft)}}><textarea aria-label="Message to SupplyAxis Copilot" value={draft} onChange={e=>setDraft(e.target.value)} maxLength={3000} rows={2} placeholder="Ask about a shipment or request a delivery plan…" disabled={busy} onKeyDown={e=>{if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();send(draft)}}}/><button className="primary" disabled={busy||!draft.trim()} type="submit"><Send size={18}/> Send</button></form><p className="copilot-disclaimer">Routing and delay estimates are simulated. Actions modify this workspace's records. Confirm status changes explicitly.</p>
    </div>
    <aside className="panel copilot-side"><div className="copilot-side-title"><Activity size={18}/><h2>Agent workspace</h2></div><p>Four connected agents, shared logistics tools.</p>{[['supplyaxis_ai','Request orchestration'],['shipment_agent','Register, retrieve and update'],['route_agent','Calculate and save delivery plans'],['analytics_agent','Operational summaries and risk']].map(([name,desc])=><div key={name} className="copilot-agent"><Bot size={19}/><div><b>{pretty(name)}</b><small>{desc}</small></div></div>)}<div className="notice"><CircleAlert size={16}/> Chat history is temporary. Shipment and plan data use the configured storage backend.</div></aside>
  </section>
}
