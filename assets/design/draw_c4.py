from pathlib import Path
from xml.sax.saxutils import escape
OUT=Path(__file__).parent
class Diagram:
 def __init__(self,w,h,title,subtitle):
  self.w,self.h=w,h; self.a=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10Z" fill="#475569"/></marker></defs><rect width="100%" height="100%" fill="white"/><g font-family="DejaVu Sans, sans-serif" fill="#172b42">']; self.text(w/2,36,title,25,True); self.text(w/2,61,subtitle,14)
 def text(self,x,y,s,size=13,bold=False,anchor='middle'):
  self.a.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{600 if bold else 400}" text-anchor="{anchor}">{escape(s)}</text>')
 def boundary(self,x,y,w,h,title):
  self.a.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" stroke="#94a3b8" stroke-width="2" stroke-dasharray="8 5" fill="none"/>'); self.text(x+15,y+25,title,15,True,'start')
 def box(self,x,y,w,h,title,typ,desc=(),kind='inner'):
  bg,stroke={'inner':('#edf4ff','#4571ae'),'own':('#dbeafe','#1d4ed8'),'ext':('#f1f5f9','#64748b'),'person':('#e4efff','#1d4ed8')}[kind]
  self.a.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{bg}" stroke="{stroke}" stroke-width="{2 if kind=="own" else 1.4}"/>')
  self.text(x+w/2,y+22,title,15,True); self.text(x+w/2,y+41,typ,11)
  for i,s in enumerate(desc):self.text(x+w/2,y+60+16*i,s,12)
 def edge(self,points,label,tx,ty,anchor='middle',dash=False):
  p=' '.join(f'{x},{y}' for x,y in points); dash_attr='stroke-dasharray="5 4"' if dash else ''; self.a.append(f'<polyline points="{p}" fill="none" stroke="#475569" stroke-width="1.7" {dash_attr} marker-end="url(#arrow)"/>')
  # white halo keeps labels legible without masking line endings
  for i,s in enumerate(label.split('\n')):
   self.a.append(f'<text x="{tx}" y="{ty+14*i}" text-anchor="{anchor}" font-size="11.5" fill="white" stroke="white" stroke-width="3" stroke-linejoin="round">{escape(s)}</text><text x="{tx}" y="{ty+14*i}" text-anchor="{anchor}" font-size="11.5" fill="#334155">{escape(s)}</text>')
 def save(self,name,legend):
  self.text(24,self.h-18,legend,12,False,'start'); (OUT/name).write_text(''.join(self.a)+'</g></svg>',encoding='utf-8')
# C2: lanes, edge direction = initiator/dependency, not response.
d=Diagram(1560,1170,'C2 — Диаграмма программных контейнеров','Система автоматизированного развёртывания и централизованного мониторинга блокчейн-узлов')
d.boundary(24,225,1512,770,'Граница проектируемой системы')
# external
for args in [(42,95,250,77,'GitHub','[External System]',('Код и конфигурации',),'ext'),(644,95,270,77,'Администратор','[Person]',('Управляет и анализирует',),'person'),(42,1020,350,73,'Bitcoin / Cosmos Hub','[External Systems]',('Глобальные P2P-сети',),'ext'),(458,1020,320,73,'Публичные RPC / API','[External Systems]',('Источники эталонной высоты',),'ext'),(842,1020,295,73,'Telegram','[External System]',('Доставка уведомлений',),'ext')]: d.box(*args)
# deploy + nodes
for args in [(54,275,340,86,'Управление развёртыванием','[Container: Ansible CLI]',('Раздельные playbook, inventory, Compose',),'own'),(54,492,340,82,'Узел Bitcoin','[Container: Bitcoin Core]',('Pruned; постоянный том',),'inner'),(54,660,340,82,'Узел Cosmos Hub','[Container: Gaia / CometBFT]',('Pruned; постоянный том',),'inner'),(448,390,310,88,'Python-коллектор','[Container: Python]',('Адаптеры, эталон, отставание',),'own'),(448,555,145,78,'Node Exporter','[Container]',('Метрики хоста',),'inner'),(613,555,145,78,'cAdvisor','[Container]',('Метрики Docker',),'inner'),(822,390,295,88,'Prometheus','[Container: TSDB + rules]',('Сбор метрик, правила, том',),'inner'),(822,275,295,78,'Grafana','[Container: web app]',('Дашборды',),'inner'),(822,790,295,82,'Alertmanager','[Container: service]',('Маршрутизация оповещений',),'inner'),(1200,390,310,88,'Filebeat','[Container: agent]',('Читает журналы контейнеров',),'inner'),(1200,555,310,78,'Logstash','[Container: pipeline]',('Обработка и нормализация',),'inner'),(1200,790,310,82,'Elasticsearch','[Container: index store]',('Индекс логов, постоянный том',),'inner'),(1200,275,310,78,'Kibana','[Container: web app]',('Поиск и анализ логов',),'inner')]: d.box(*args)
# control and user
E=d.edge
E([(644,135),(340,135),(340,195),(224,195),(224,275)],'Запускает CLI',480,127)
E([(54,318),(38,318),(38,133),(42,133)],'Git / HTTPS',47,203,'start')
E([(780,172),(780,200),(969,200),(969,275)],'HTTPS',865,193)
E([(914,135),(1355,135),(1355,275)],'HTTPS',1135,127)
E([(150,361),(150,492)],'SSH / Compose',162,431,'start')
E([(85,361),(85,387),(43,387),(43,701),(54,701)],'SSH / Compose',48,615,'start')
E([(394,318),(603,318),(603,390)],'Конфигурация / Compose',515,309)
E([(394,290),(800,290),(800,408),(822,408)],'Targets / rules (SSH)',592,282)
# monitor queries
E([(448,414),(420,414),(420,533),(394,533)],'JSON-RPC',416,480,'end')
E([(448,453),(411,453),(411,701),(394,701)],'HTTP RPC',419,653,'start')
E([(822,434),(758,434)],'GET /metrics',790,426)
E([(865,478),(865,510),(520,510),(520,555)],'GET /metrics',696,502)
E([(920,478),(920,532),(685,532),(685,555)],'GET /metrics',804,524)
E([(970,353),(970,390)],'PromQL / HTTP',982,375,'start')
E([(970,478),(970,790)],'Alert API / HTTP',982,681,'start')
E([(603,478),(603,491),(780,491),(780,947),(618,947),(618,1020)],'HTTPS / API',690,939)
# nodes p2p
E([(130,574),(130,620),(35,620),(35,1057),(42,1057)],'Bitcoin P2P',45,965,'start')
E([(224,742),(224,1020)],'CometBFT P2P',236,901,'start')
# logging: use explicit shared log mount, filebeat reads it (not network to nodes)
d.box(448,790,310,82,'Журналы контейнеров','[Container: файловое хранилище]',('BTC, ATOM и коллектор',),'inner')
E([(394,554),(429,554),(429,812),(448,812)],'Запись логов',435,750,'start')
E([(394,730),(410,730),(410,846),(448,846)],'Запись',415,859,'start')
E([(750,478),(770,478),(770,777),(603,777),(603,790)],'Запись логов',671,769)
E([(1355,478),(1355,490),(1170,490),(1170,755),(730,755),(730,790)],'Читает файлы (read-only)',1060,747)
E([(1355,478),(1355,555)],'Beats / TLS',1367,529,'start')
E([(1355,633),(1355,790)],'HTTPS / Bulk API',1367,708,'start')
E([(1510,314),(1523,314),(1523,831),(1510,831)],'HTTPS / Search API',1516,739,'end')
E([(970,872),(970,1020)],'HTTPS / Bot API',982,959,'start')
d.text(24,1130,'Ansible независимо применяет роли узлов, мониторинга и логирования; регистрирует внешне управляемый узел без переустановки.',12,False,'start')
d.text(24,1147,'Связи управления всеми сервисами не повторены; узлы managed=false исключены из операций обновления клиента.',12,False,'start')
d.save('c2-containers.svg','Обозначения: синий контур — компоненты системы; насыщенный синий — собственные модули; серый — внешние системы. Стрелка — инициатор взаимодействия или запись данных.')
# C3
s=Diagram(1370,980,'C3 — Компоненты Python-коллектора','Внутренняя структура, проверка источников и выдача унифицированных метрик')
s.boundary(235,105,895,795,'Граница контейнера Python-коллектора')
for args in [(20,153,190,92,'Конфигурация','[YAML / secrets]',('Узлы, интервалы', 'Допуск источников'), 'ext'),(20,360,190,78,'Bitcoin Core','[Container]',('Локальный RPC',),'ext'),(20,530,190,78,'Gaia / CometBFT','[Container]',('Локальный RPC',),'ext'),(1150,360,200,92,'Публичные API','[External Systems]',('BTC / ATOM','Независимые источники'),'ext'),(1150,770,200,78,'Prometheus','[Container]',('Опрос экспортёра',),'ext')]:s.box(*args)
for args in [(475,155,350,84,'Загрузчик конфигурации','[Component: Python]',('Проверяет параметры и ссылки на секреты',),'inner'),(475,280,350,84,'Планировщик опроса','[Component: Python]',('Параллельные проверки, таймауты',),'inner'),(270,420,360,84,'Адаптеры локальных узлов','[Component: Python]',('Общий интерфейс; Bitcoin / Cosmos',),'own'),(735,420,360,84,'Адаптеры публичных источников','[Component: Python]',('Опрос, валидация ответов',),'own'),(735,565,360,84,'Модуль эталонной высоты','[Component: Python]',('Согласование, свежесть, кворум',),'own'),(270,565,360,84,'Нормализация и сравнение','[Component: Python]',('Высота, отставание, валидность',),'own'),(270,770,360,84,'Снимок метрик','[Component: Python / RAM]',('Атомарная замена, время обновления',),'inner'),(735,770,360,84,'HTTP-экспортёр','[Component: prometheus_client]',('Выдаёт /metrics, не опрашивает RPC',),'inner')]:s.box(*args)
E=s.edge
E([(475,195),(210,195)],'Читает настройки',342,187)
E([(650,239),(650,280)],'Параметры',665,264,'start')
E([(545,364),(545,392),(450,392),(450,420)],'Запускает опрос',482,384)
E([(755,364),(755,392),(915,392),(915,420)],'Запускает опрос',835,384)
E([(270,445),(225,445),(225,399),(210,399)],'JSON-RPC',243,436,'end')
E([(270,481),(225,481),(225,569),(210,569)],'HTTP RPC',243,522,'end')
E([(1095,465),(1128,465),(1128,405),(1150,405)],'HTTPS / API',1126,453,'end')
E([(915,504),(915,565)],'Ответы и время опроса',930,538,'start')
E([(735,608),(630,608)],'Высота / unknown',682,599)
E([(450,504),(450,565)],'Локальные данные',465,538,'start')
E([(450,649),(450,770)],'Публикует снимок',466,717,'start')
E([(735,812),(630,812)],'Читает снимок',682,803)
E([(1150,809),(1095,809)],'GET /metrics',1121,796)
s.save('c3-collector.svg','Обозначения: синие элементы — компоненты коллектора; серые — внешние по отношению к нему. Стрелки показывают вызовы или передачу результатов.')
