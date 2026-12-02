from pathlib import Path
from xml.etree import ElementTree as E
from xml.sax.saxutils import escape
from collections import Counter

OUT=Path(__file__).parent
W,H=1160,1390
NS={'bpmn':'http://www.omg.org/spec/BPMN/20100524/MODEL','bpmndi':'http://www.omg.org/spec/BPMN/20100524/DI','dc':'http://www.omg.org/spec/DD/20100524/DC','di':'http://www.omg.org/spec/DD/20100524/DI','xsi':'http://www.w3.org/2001/XMLSchema-instance'}
for p,u in NS.items(): E.register_namespace(p,u)
def tag(p,n): return '{'+NS[p]+'}'+n
def el(parent,p,n,**kw): return E.SubElement(parent,tag(p,n),{k:str(v) for k,v in kw.items()})
def node(i,k,l,x,y,lines,**kw):
    w,h=(240,70) if k.endswith('Task') else (52,52) if k=='exclusiveGateway' else (38,38)
    return dict(id=i,kind=k,lane=l,x=x,y=y,w=kw.get('w',w),h=kw.get('h',h),lines=lines,**{a:b for a,b in kw.items() if a not in ['w','h']})
def edge(a,b,pts,label='',labelpos=None): return dict(a=a,b=b,pts=pts,label=label,labelpos=labelpos)
def build(mode):
    A='admin'; T='tools'; S='serviceTask'; U='userTask'; G='exclusiveGateway'; I='intermediateCatchEvent'; ST='startEvent'; EN='endEvent'
    if mode=='as-is':
        title='AS-IS — ручное развёртывание и сопровождение узла'
        lanes={'admin':'Администратор','tools':'Сервер и отдельные инструменты'}
        n=[node('start',ST,A,410,142,['Запрос на операцию']),node('choose',U,A,410,220,['Выбрать операцию','и параметры']),node('manual',U,A,410,320,['Подготовить конфиги,','команды и проверки']),node('execute',S,T,850,320,['Выполнить команды','установки / обновления /','подключения мониторинга'],h=84),node('verify',U,A,410,420,['Проверить запуск, RPC','и настройки мониторинга']),node('ok',G,A,410,510,['Операция','успешна?']),node('failure',U,A,145,510,['Разобрать ошибку','операции'],w=180),node('failend',EN,A,145,620,['Операция не завершена']),node('timer',I,A,410,620,['Наступил срок','ручной проверки'],timer='${manual_check_cycle}'),node('request',U,A,410,725,['Вручную запросить','локальные и публичные','данные, ресурсы и логи'],h=82),node('read',S,T,850,725,['Вернуть результаты','RPC, API и проверок']),node('compare',U,A,410,830,['Проверить актуальность,','сравнить высоты и','оценить состояние'],h=82),node('incident',G,A,410,935,['Сбой или','нет данных?']),node('diagnose',U,A,410,1040,['Диагностировать проблему,','зафиксировать результат','и принять меры'],h=82),node('join',G,A,410,1140,[]),node('again',G,A,410,1240,['Продолжать','сопровождение?']),node('end',EN,A,410,1335,['Сопровождение завершено'])]
        e=[edge('start','choose',[(410,161),(410,185)]),edge('choose','manual',[(410,255),(410,285)]),edge('manual','execute',[(530,320),(730,320)]),edge('execute','verify',[(850,362),(850,420),(530,420)]),edge('verify','ok',[(410,455),(410,484)]),edge('ok','failure',[(384,510),(235,510)],'Нет',(305,490)),edge('failure','failend',[(145,545),(145,601)]),edge('ok','timer',[(410,536),(410,601)],'Да',(430,558)),edge('timer','request',[(410,639),(410,684)]),edge('request','read',[(530,725),(730,725)]),edge('read','compare',[(850,760),(850,830),(530,830)]),edge('compare','incident',[(410,871),(410,909)]),edge('incident','diagnose',[(410,961),(410,999)],'Да',(428,979)),edge('incident','join',[(436,935),(570,935),(570,1140),(436,1140)],'Нет',(509,918)),edge('diagnose','join',[(410,1081),(410,1114)]),edge('join','again',[(410,1166),(410,1214)]),edge('again','timer',[(384,1240),(65,1240),(65,660),(410,660),(410,639)],'Да',(245,1222)),edge('again','end',[(410,1266),(410,1316)],'Нет',(430,1290))]
        # loop arrives from left at the timer rather than crossing the outgoing sequence flow
        e[-2]['pts']=[(384,1240),(65,1240),(65,660),(330,660),(330,620),(391,620)]
    else:
        title='TO-BE — автоматизированное развёртывание и сопровождение узла'
        lanes={'admin':'Администратор','tools':'Средства автоматизации и мониторинга'}
        n=[node('start',ST,A,410,142,['Запрос на операцию']),node('choose',U,A,410,220,['Выбрать узел, операцию','и параметры в Inventory']),node('run',U,A,410,320,['Запустить нужный playbook','или комплексный site.yml']),node('execute',S,T,850,320,['Развернуть / обновить узел','или компонент, либо','подключить существующий узел'],h=84),node('verify',S,T,850,420,['Проверить результат, RPC','и регистрацию мониторинга','если применимо'],h=82),node('ok',G,T,850,510,['Операция','успешна?']),node('failure',U,A,410,510,['Получить отчёт об ошибке','и выполнить диагностику']),node('failend',EN,A,410,620,['Операция не завершена']),node('timer',I,T,850,620,['Очередной цикл','мониторинга'],timer='${monitoring_cycle}'),node('collect',S,T,850,725,['Опросить узлы и публичные','источники; собрать метрики','и журналы'],h=82),node('evaluate',S,T,850,830,['Проверить эталон, lag,','RPC, пиры, ресурсы;','оценить правила'],h=82),node('notify',G,T,850,935,['Требуется','уведомление?']),node('send',S,T,850,1040,['Передать оповещение','в Telegram через','Alertmanager'],h=82),node('diagnose',U,A,410,1040,['Получить уведомление;','при необходимости','диагностировать и устранить'],h=82),node('join',G,T,850,1140,[]),node('again',G,T,850,1240,['Продолжать','сопровождение?']),node('end',EN,T,850,1335,['Сопровождение завершено'])]
        e=[edge('start','choose',[(410,161),(410,185)]),edge('choose','run',[(410,255),(410,285)]),edge('run','execute',[(530,320),(730,320)]),edge('execute','verify',[(850,362),(850,379)]),edge('verify','ok',[(850,461),(850,484)]),edge('ok','failure',[(824,510),(530,510)],'Нет',(675,492)),edge('failure','failend',[(410,545),(410,601)]),edge('ok','timer',[(850,536),(850,601)],'Да',(870,558)),edge('timer','collect',[(850,639),(850,684)]),edge('collect','evaluate',[(850,766),(850,789)]),edge('evaluate','notify',[(850,871),(850,909)]),edge('notify','send',[(850,961),(850,999)],'Да',(870,979)),edge('notify','join',[(876,935),(1040,935),(1040,1140),(876,1140)],'Нет',(950,917)),edge('send','diagnose',[(730,1040),(530,1040)]),edge('diagnose','join',[(410,1081),(410,1140),(824,1140)]),edge('join','again',[(850,1166),(850,1214)]),edge('again','timer',[(876,1240),(1115,1240),(1115,620),(869,620)],'Да',(980,1222)),edge('again','end',[(850,1266),(850,1316)],'Нет',(870,1290))]
    # Two independent triggers: a requested maintenance operation and a recurring monitoring cycle.
    # The monitoring cycle is not blocked by the operation or by handling a previous incident.
    axis=410 if mode=='as-is' else 850
    for v in n:
        if v['id']=='timer': v.update(kind='startEvent',y=660)
        if v['id']=='failend': v.update(y=590)
        if v['id']=='end': v.update(y=1250,lines=['Цикл проверки завершён'])
        if v['id']=='execute' and mode=='to-be': v['lines']=['Развернуть / обновить','узел или компонент;','либо зарегистрировать узел']
        if v['id']=='diagnose' and mode=='to-be': v['lines']=['При получении уведомления:','диагностика и принятие мер']
    n=[v for v in n if v['id']!='again']
    n.append(node('successend',EN,A if mode=='as-is' else T,axis,590,['Операция завершена']))
    e=[v for v in e if v['a']!='again' and v['b']!='again' and not (v['a']=='ok' and v['b']=='timer')]
    for v in e:
        if v['b']=='failend': v['pts'][-1]=(v['pts'][-1][0],571)
        if v['a']=='timer': v['pts'][0]=(axis,679)
        if mode=='as-is' and v['a']=='ok' and v['b']=='failure': v['labelpos']=(270,497)
    e.append(edge('ok','successend',[(axis,536),(axis,571)],'Да',(axis+23,554)))
    e.append(edge('join','end',[(axis,1166),(axis,1231)]))
    return title,lanes,n,e

def export(mode):
    title,lanes,nodes,edges=build(mode); nd={n['id']:n for n in nodes}
    prefix='As' if mode=='as-is' else 'To'
    def nid(i): return prefix+'_'+i
    defs=E.Element(tag('bpmn','definitions'),{'id':prefix+'_Definitions','targetNamespace':'https://example.org/blockchain-node-monitoring/bpmn'})
    proc=el(defs,'bpmn','process',id=prefix+'_Process',name=title,isExecutable='false')
    ls=el(proc,'bpmn','laneSet',id=prefix+'_LaneSet')
    for key,name in lanes.items():
        lane=el(ls,'bpmn','lane',id=nid(key),name=name)
        for n in nodes:
            if n['lane']==key: el(lane,'bpmn','flowNodeRef').text=nid(n['id'])
    incoming={n['id']:[] for n in nodes}; outgoing={n['id']:[] for n in nodes}
    for i,e in enumerate(edges):
        e['id']=nid('flow'+str(i+1)); incoming[e['b']].append(e['id']); outgoing[e['a']].append(e['id'])
    for n in nodes:
        props={'id':nid(n['id'])}
        if n['lines']: props['name']=' '.join(n['lines'])
        if n['kind']=='exclusiveGateway': props['gatewayDirection']='Converging' if n['id']=='join' else 'Diverging'
        f=el(proc,'bpmn',n['kind'],**props)
        for i in incoming[n['id']]: el(f,'bpmn','incoming').text=i
        for i in outgoing[n['id']]: el(f,'bpmn','outgoing').text=i
        if 'timer' in n:
            timer=el(f,'bpmn','timerEventDefinition',id=nid(n['id']+'_def'))
            dur=el(timer,'bpmn','timeCycle'); dur.set(tag('xsi','type'),'bpmn:tFormalExpression'); dur.text=n['timer']
    for e in edges:
        props={'id':e['id'],'sourceRef':nid(e['a']),'targetRef':nid(e['b'])}
        if e['label']: props['name']=e['label']
        el(proc,'bpmn','sequenceFlow',**props)
    coll=el(defs,'bpmn','collaboration',id=prefix+'_Collaboration'); el(coll,'bpmn','participant',id=prefix+'_Pool',name='Развёртывание и сопровождение',processRef=prefix+'_Process')
    dia=el(defs,'bpmndi','BPMNDiagram',id=prefix+'_Diagram'); plane=el(dia,'bpmndi','BPMNPlane',id=prefix+'_Plane',bpmnElement=prefix+'_Collaboration')
    def shape(id,x,y,w,h,**props):
        sh=el(plane,'bpmndi','BPMNShape',id=id+'_di',bpmnElement=id,**props); el(sh,'dc','Bounds',x=x,y=y,width=w,height=h); return sh
    shape(prefix+'_Pool',20,77,1120,1290,isHorizontal='false')
    shape(nid('admin'),20,102,590,1265,isHorizontal='false'); shape(nid('tools'),610,102,530,1265,isHorizontal='false')
    for n in nodes:
        sh=shape(nid(n['id']),n['x']-n['w']/2,n['y']-n['h']/2,n['w'],n['h'],**({'isMarkerVisible':'true'} if n['kind']=='exclusiveGateway' else {}))
        if not n['kind'].endswith('Task') and n['lines']:
            x,y=labelpos(n); label=el(sh,'bpmndi','BPMNLabel'); el(label,'dc','Bounds',x=x-94,y=y-14,width=188,height=len(n['lines'])*15)
    for e in edges:
        de=el(plane,'bpmndi','BPMNEdge',id=e['id']+'_di',bpmnElement=e['id'])
        for x,y in e['pts']: el(de,'di','waypoint',x=x,y=y)
        if e['label']:
            x,y=e['labelpos']; la=el(de,'bpmndi','BPMNLabel'); el(la,'dc','Bounds',x=x-18,y=y-12,width=36,height=16)
    E.indent(defs,space='  '); E.ElementTree(defs).write(OUT/(mode+'.bpmn'),encoding='utf-8',xml_declaration=True)
    # SVG render from same model
    s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">', '<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10Z" fill="#34485b"/></marker></defs>', '<rect width="100%" height="100%" fill="white"/>']
    def text(x,y,lines,size=15,weight=400,color='#183047',align='middle',step=17):
        s.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans, sans-serif" font-size="{size}" font-weight="{weight}" text-anchor="{align}" fill="{color}">')
        for i,line in enumerate(lines): s.append(f'<tspan x="{x}" dy="{0 if i==0 else step}">{escape(line)}</tspan>')
        s.append('</text>')
    text(580,30,[title],21,600); text(580,54,['BPMN 2.0 • независимые сценарии эксплуатации • проектная модель'],13,color='#51667a')
    s.extend(['<rect x="20" y="77" width="1120" height="1290" fill="white" stroke="#34485b" stroke-width="1.5"/>','<rect x="20" y="77" width="1120" height="25" fill="#e2e8f0" stroke="#34485b"/>','<rect x="20" y="102" width="590" height="1265" fill="#f8fafc" stroke="#34485b"/>','<rect x="610" y="102" width="530" height="1265" fill="#f1f5f9" stroke="#34485b"/>'])
    text(580,94,['Развёртывание и сопровождение'],13,600); text(130,124,[lanes['admin']],13,600,align='start'); text(625,124,[lanes['tools']],13,600,align='start')
    s.append('<path d="M20 631 H1140" stroke="#8094a6" stroke-dasharray="5 4"/>')
    text(32,649,['Периодическая проверка'],12,600,align='start')
    for e in edges:
        s.append('<polyline points="'+' '.join(f'{x},{y}' for x,y in e['pts'])+'" fill="none" stroke="#34485b" stroke-width="1.6" stroke-linejoin="round" marker-end="url(#arrow)"/>')
        if e['label']:
            x,y=e['labelpos']; s.append(f'<rect x="{x-19}" y="{y-13}" width="38" height="18" fill="#fff" rx="3"/>');text(x,y,[e['label']],13,600)
    for n in nodes:
        x,y,w,h=n['x'],n['y'],n['w'],n['h']; k=n['kind']
        if k.endswith('Task'):
            fill='#e7f0fa' if k=='serviceTask' else '#ffffff'
            s.append(f'<rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" rx="9" fill="{fill}" stroke="#34485b" stroke-width="1.7"/>')
            ix,iy=x-w/2+13,y-h/2+13
            if k=='userTask': s.append(f'<circle cx="{ix}" cy="{iy-3}" r="3" fill="none" stroke="#34485b"/><path d="M{ix-5} {iy+6} q0 -8 5 -8 q5 0 5 8" fill="none" stroke="#34485b"/>')
            else: s.append(f'<g transform="translate({ix} {iy})"><circle r="5" stroke="#34485b" fill="none"/><circle r="1.6" fill="#34485b"/><path d="M0 -8V-5 M0 5V8 M-8 0H-5 M5 0H8 M-5.7 -5.7L-3.5 -3.5 M5.7 5.7L3.5 3.5 M-5.7 5.7L-3.5 3.5 M5.7 -5.7L3.5 -3.5" stroke="#34485b" stroke-width="1.5"/></g>')
            text(x,y-(len(n['lines'])-1)*8.5+5,n['lines'],14)
        elif k=='exclusiveGateway':
            s.append(f'<path d="M{x} {y-26}L{x+26} {y}L{x} {y+26}L{x-26} {y}Z" stroke="#34485b" stroke-width="1.6" fill="#fff4d8"/><path d="M{x-9} {y-9}L{x+9} {y+9} M{x+9} {y-9}L{x-9} {y+9}" stroke="#34485b" stroke-width="2.5"/>')
        else:
            s.append(f'<circle cx="{x}" cy="{y}" r="19" stroke="#34485b" stroke-width="{3.6 if k=="endEvent" else 1.7}" fill="white"/>')
            if 'timer' in n: s.append(f'<circle cx="{x}" cy="{y}" r="10" stroke="#34485b" fill="none"/><path d="M{x} {y-7} V{y} L{x+5} {y+3}" stroke="#34485b" fill="none"/>')
        if not k.endswith('Task') and n['lines']:
            xx,yy=labelpos(n); text(xx,yy,n['lines'],12,500,step=15)
    s.append('</svg>'); (OUT/(mode+'.svg')).write_text('\n'.join(s),encoding='utf8')

def labelpos(n):
    x,y=n['x'],n['y']; k=n['kind']; i=n['id']
    if i=='start': return x+122,y+4
    if i in ('failend','successend'): return x,y+33
    if i=='end': return x,y+35
    if i=='timer': return x+105,y-4
    if k=='exclusiveGateway': return (x-90,y-38) if i=='ok' else (x-90,y-30)
    return x,y+35

if __name__=='__main__':
    for mode in ('as-is','to-be'): export(mode)
