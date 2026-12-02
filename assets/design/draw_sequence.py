from pathlib import Path
from xml.sax.saxutils import escape
import math
OUT=Path(__file__).parent
# Editable diagram definitions: msg, self, note, combined fragment.
def M(a,b,s,kind='call'): return ('msg',a,b,s,kind)
def S(a,s): return M(a,a,s)
def N(a,b,s): return ('note',a,b,s)
def F(op,*branches): return ('frame',op,branches)

def render(name,title,subtitle,participants,ops):
    n=len(participants); step=245 if n<=7 else 230; margin=135; w=margin*2+step*(n-1); xs={a:margin+i*step for i,(a,_) in enumerate(participants)}
    fg='#172b42'; line='#475569'; blue='#1d4ed8'; a=[]; frames=[]; y=155
    def text(x,y,s,size=15,bold=False,anchor='middle',color=fg):
        a.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{600 if bold else 400}" text-anchor="{anchor}" fill="{color}">{escape(s)}</text>')
    def rect(x,y,ww,hh,fill,stroke,rx=0): a.append(f'<rect x="{x}" y="{y}" width="{ww}" height="{hh}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="1.3"/>')
    def split(s,k):
        out=[]
        for p in s.split('\n'):
            words=p.split(); v=''
            for word in words:
                if v and len(v+' '+word)>k: out.append(v); v=word
                else: v=(v+' '+word).strip()
            out.append(v)
        return out
    def draw(ops,depth=0):
        nonlocal y
        for op in ops:
            if op[0]=='msg':
                _,p,q,s,kind=op; x1,x2=xs[p],xs[q]; selfcall=p==q
                cap=31 if selfcall else max(22,int((abs(x2-x1)-25)/8.6)); ls=split(s,cap)
                if selfcall:
                    right=x1<w-margin-10; xx=x1+20 if right else x1-20
                    for i,t in enumerate(ls): text(xx,y+16*i,t,14,False,'start' if right else 'end')
                    yy=y+16*len(ls)+1; bend=x1+(49 if right else -49)
                    a.append(f'<path d="M{x1} {yy} H{bend} V{yy+20} H{x1}" fill="none" stroke="{line}" stroke-width="1.5" marker-end="url(#call)"/>'); y=yy+42
                else:
                    for i,t in enumerate(ls): text((x1+x2)/2,y+16*i,t,14)
                    yy=y+16*len(ls)+2; marker='reply' if kind in ('reply','async') else 'call'; dash=' stroke-dasharray="6 4"' if kind=='reply' else ''
                    a.append(f'<line x1="{x1}" y1="{yy}" x2="{x2}" y2="{yy}" stroke="{line}" stroke-width="1.5"{dash} marker-end="url(#{marker})"/>'); y=yy+27
            elif op[0]=='note':
                _,p,q,s=op; x1,x2=sorted((xs[p],xs[q])); x1-=96; x2+=96; ls=split(s,max(22,int((x2-x1-34)/8.5))); hh=22+18*len(ls)
                rect(x1,y-7,x2-x1,hh,'#fff8e7','#bc8b32',5)
                for i,t in enumerate(ls):text((x1+x2)/2,y+11+18*i,t,14)
                y+=hh+13
            else:
                _,typ,branches=op; left=16+depth*18; right=w-left; top=y-8; y+=22
                for i,(guard,body) in enumerate(branches):
                    if i:
                        a.append(f'<line x1="{left}" y1="{y-12}" x2="{right}" y2="{y-12}" stroke="#64748b" stroke-dasharray="6 4"/>'); y+=7
                    text(left+100,y,guard,14,True,'start'); y+=28; draw(body,depth+1)
                bottom=y-8; frames.append(f'<rect x="{left}" y="{top}" width="{right-left}" height="{bottom-top}" fill="none" stroke="#64748b" stroke-width="1.4"/><path d="M{left} {top} h78 v19 l-12 9 h-66 Z" fill="#e2e8f0" stroke="#64748b" stroke-width="1.2"/><text x="{left+10}" y="{top+18}" font-size="14" font-weight="600" fill="{fg}">{typ}</text>'); y+=14
    draw(ops); h=y+62
    header=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><defs><marker id="call" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L10 5 L0 10Z" fill="{line}"/></marker><marker id="reply" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L10 5 L0 10" fill="none" stroke="{line}" stroke-width="1.4"/></marker></defs><rect width="100%" height="100%" fill="white"/><g font-family="DejaVu Sans, sans-serif">'
    body=a; a=[]
    text(w/2,36,title,25,True); text(w/2,63,subtitle,15)
    for key,label in participants:
        x=xs[key]; rect(x-105,80,210,49,'#edf4ff','#4571ae',5)
        ls=label.split('\n')
        for i,t in enumerate(ls): text(x,101+i*17,t,14,i==0)
        a.append(f'<line x1="{x}" y1="129" x2="{x}" y2="{y-3}" stroke="#94a3b8" stroke-width="1.2" stroke-dasharray="5 5"/>')
    a.extend(frames); a.extend(body)
    text(24,h-19,'Обозначения: сплошная стрелка — вызов / сообщение; пунктирная — ответ; alt — варианты; opt — условие; loop — повторение; par — параллельные операции.',13,False,'start')
    (OUT/name).write_text(header+''.join(a)+'</g></svg>',encoding='utf-8')

render('sequence-deployment.svg','UML Sequence — развёртывание и сопровождение','Независимые операции: установка, обновление, регистрация и настройка мониторинга',[
 ('A','Администратор'),('I','Ansible\nуправление'),('V','VPS\nDocker Compose'),('B','Блокчейн-узел\nBTC / ATOM'),('C','Python-коллектор'),('P','Prometheus')],[
 M('A','I','Запуск выбранного playbook и параметры цели'),S('I','Проверить inventory, операцию, совместимость версии и секреты'),
 N('I','V','site.yml объединяет сценарии; при отдельной операции затрагиваются только выбранные компоненты.'),
 M('I','V','SSH: проверить доступ и необходимые зависимости'),M('V','I','Статус подготовки','reply'),
 F('alt',('[Подготовка успешна]',[
 F('alt',('[Развёртывание или обновление управляемого узла]',[
 M('I','V','Применить конфигурацию и Compose; сохранить тома'),M('V','B','Запустить / обновить при необходимости'),M('B','V','Статус контейнера','reply'),M('V','I','Результат применения','reply')]),
 ('[Регистрация существующего узла]',[S('I','Не менять клиент, конфигурацию и данные узла')]),
 ('[Отдельное изменение мониторинга или логирования]',[M('I','V','Применить только выбранные роли / сервисы'),M('V','I','Результат применения и проверки','reply')])) ,
 F('alt',('[Операция выполнена; проверка узла применима]',[
 M('I','B','Проверить RPC и версию с таймаутом'),M('B','I','Ответ / таймаут / ошибка','reply'),
 F('alt',('[RPC доступен]',[
 F('opt',('[Регистрация или изменение целей необходимо]',[
 M('I','V','Настроить экспортёры и Filebeat при необходимости'),M('I','C','Применить конфигурацию адаптера'),M('C','I','Результат проверки / применения','reply'),M('I','P','Применить targets и правила при изменении'),M('P','C','GET /metrics'),M('C','P','Снимок / ошибка','reply'),M('P','I','Проверка цели и метрик','reply')])) ,
 F('alt',('[Все применимые проверки успешны]',[M('I','A','Операция успешна; синхронизация отдельно','reply')]),('[Ошибка регистрации]',[M('I','A','Узел работает; мониторинг не готов, детали ошибки','reply')]))]),('[RPC недоступен]',[M('I','A','Запуск не подтверждён; отчёт об ошибке','reply')]))]),
 ('[Отдельная операция над сервисом успешна]',[M('I','A','Результат проверки выбранного сервиса','reply')]),('[Ошибка выполнения]',[M('I','A','Сообщить ошибку; не удалять данные','reply')]))]),
 ('[Ошибка проверки или подготовки]',[M('I','A','Остановить сценарий; сообщить причину','reply')]))
 ])

render('sequence-collection.svg','UML Sequence — сбор метрик и сравнение высот','Независимые циклы RPC-опроса и выдачи снимка метрик',[
 ('S','Планировщик\nколлектора'),('L','Локальный\nадаптер'),('B','Локальный узел\nBTC / ATOM'),('A','Публичные\nадаптеры'),('R','Публичные\nRPC / API'),('Q','Модуль эталона'),('N','Нормализатор'),('T','Снимок\nметрик'),('H','HTTP-экспортёр'),('P','Prometheus')],[
 N('S','P','Интервалы, таймауты и допуски задаются отдельно для каждой сети. Циклы опроса и HTTP-выдачи независимы.'),
 F('par',('[Цикл получения данных]',[
 F('loop',('[Каждый интервал опроса]',[
 F('par',('[Локальный RPC]',[M('S','L','Опрос узла'),M('L','B','RPC: высота, пиры, синхронизация'),M('B','L','Данные / ошибка / таймаут','reply'),M('L','S','Результат с меткой времени','reply')]),('[Публичные источники]',[M('S','A','Опрос источников сети'),M('A','R','HTTPS: параллельные запросы'),M('R','A','Ответы / ошибки / таймауты','reply'),M('A','Q','Высоты, доступность, время'),S('Q','Проверить сеть, формат, свежесть наблюдений, кворум и согласованность'),M('Q','A','Эталон и признак валидности','reply'),M('A','S','Результат эталона','reply')])) ,
 M('S','N','Локальные данные + результат эталона'),
 F('alt',('[Обе высоты валидны, локальная не выше эталона]',[S('N','Вычислить отставание и нормализовать метрики')]),('[Иначе: невалидные данные или локальная высота выше эталона]',[S('N','Отметить lag как неизвестный; сохранить диагностические признаки')])) ,
 M('N','T','Атомарно заменить снимок; метки свежести и валидности'),
 ]))]),('[Независимый цикл Prometheus]',[
 F('loop',('[Каждый scrape_interval]',[M('P','H','GET /metrics'),M('H','T','Читать последний снимок'),M('T','H','Метрики и время обновления','reply'),M('H','P','Экспорт метрик; без новых RPC-вызовов','reply'),S('P','Сохранить выборку; проверить свежесть и доступность')]))]))
 ])

render('sequence-alerting.svg','UML Sequence — обнаружение неисправности и оповещение','Правила Prometheus, маршрутизация Alertmanager и обработка неопределённости',[
 ('C','Python-коллектор\nи экспортёры'),('P','Prometheus'),('A','Alertmanager'),('T','Telegram\nBot API'),('U','Администратор')],[
 F('loop',('[Периодический сбор и независимая оценка правил]',[
 M('P','C','GET /metrics'),M('C','P','Метрики / ошибки / отсутствие ответа','reply'),S('P','Проверить свежесть, доступность и правила по сети'),
 F('alt',('[Валидные данные, рабочий режим, порог отставания превышен]',[
 S('P','При новом нарушении: PENDING; отсчитывать for'),F('opt',('[Нарушение сохраняется весь интервал for]',[S('P','FIRING: отставание узла'),M('P','A','Передать / обновить firing alert'),S('A','Группировка, дедупликация, маршрут'),M('A','T','Отправить уведомление HTTPS'),M('T','A','Результат API','reply'),M('T','U','Сообщение о неисправности','async')]))]),
 ('[Данные отсутствуют, устарели или эталон невалиден]',[S('P','Не считать lag достоверным; отдельное правило мониторинга'),F('opt',('[Условие проблемы мониторинга сохраняется]',[M('P','A','FIRING: RPC / эталон / свежесть'),M('A','T','Отправить уведомление о проблеме данных'),M('T','U','Состояние узла не подтверждено','async')]))]),
 ('[Валидные данные, рабочий режим, порог не превышен]',[S('P','Условие lag не выполняется'),F('opt',('[Ранее alert был FIRING]',[M('P','A','RESOLVED: условие снято'),M('A','T','Отправить уведомление, send_resolved=true'),M('T','U','Условие отставания снято','async')]))]),('[Валидные данные, первоначальная синхронизация]',[S('P','Режим первичной синхронизации; временно подавить обычный lag alert'),S('P','Независимо проверять RPC, пиры, ресурсы и прогресс узла и эталона')])) ,
 N('P','U','RESOLVED не является доказательством восстановления при потере данных. Уведомление формулируется как снятие условия; достоверность оценивается по метрикам и отдельным alerts.'),
 ])),
 N('A','U','При ошибке Bot API результат журналируется; повторные попытки выполняются по механизму Alertmanager. Успешный ответ API не подтверждает прочтение сообщения.')
 ])
