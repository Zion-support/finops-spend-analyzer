"""Generate the five static editions. Run from the repository root."""
from html import escape
from pathlib import Path

LANGS = dict(pt='Português', en='English', es='Español', fr='Français', de='Deutsch')
BASE = '/finops-spend-analyzer/'
HOST = 'https://ziontechgroup.com'


def route(c):
    return BASE if c == 'pt' else BASE + c + '/'


def lang(c):
    return 'pt-BR' if c == 'pt' else c


def render(code):
    def t(values):
        options = values.split('|')
        assert len(options) == len(LANGS)
        return escape(options[list(LANGS).index(code)])

    title = t('Revise os gastos de TI|Review IT spending|Revisa el gasto de TI|Examiner les dépenses informatiques|IT-Ausgaben prüfen')
    heading = t('Gastos mensais em reais|Monthly costs in Brazilian reais|Gastos mensuales en reales brasileños|Coûts mensuels en réaux brésiliens|Monatskosten in brasilianischen Real')
    intro = t('Some nuvem, IA e software sem contar a mesma cobrança duas vezes. Use uma fatura por período. Os dados ficam nesta aba.|Add cloud, AI and software costs. Count each charge once, using the same billing period. Your entries stay in this tab.|Suma nube, IA y software. Cuenta cada cargo una sola vez en el mismo periodo. Los datos quedan en esta pestaña.|Additionnez les coûts du cloud, de l’IA et des logiciels sur une même période, sans doublons. Les données restent dans cet onglet.|Addieren Sie Cloud-, KI- und Softwarekosten für denselben Zeitraum. Zählen Sie jede Position nur einmal. Ihre Eingaben bleiben in diesem Tab.')
    inputs = [
        ('cloud-aws', 'AWS', 8000), ('cloud-azure', 'Azure', 4000), ('cloud-gcp', 'Google Cloud', 2000),
        ('cloud-other', t('Outras nuvens|Other cloud providers|Otros proveedores de nube|Autres fournisseurs cloud|Andere Cloud-Anbieter'), 0),
        ('genai-spend', t('IA e APIs à parte|Separate AI and API charges|IA y API aparte|IA et API hors facture cloud|Separate KI- und API-Kosten'), 1800),
        ('saas-spend', t('Assinaturas de software|Software subscriptions|Suscripciones de software|Abonnements logiciels|Software-Abonnements'), 4500)]
    form = ''.join(f'<label>{label}<input type="number" min="0" max="1000000000" step="0.01" inputmode="decimal" required id="{key}" value="{value}"></label>' for key,label,value in inputs)
    options = [
        ('untagged', t('Há recursos sem responsável identificado?|Are any resources missing owner tags?|¿Hay recursos sin responsable identificado?|Certains responsables sont-ils inconnus ?|Fehlen Angaben zur Zuständigkeit?'),
         ['unknown','yes-many','yes-some','no'], 'yes-many',t('Não sei~Sim, muitos~Sim, alguns~Não|Unsure~Yes, many~Yes, some~No|No lo sé~Sí, muchos~Sí, algunos~No|Je ne sais pas~Beaucoup~Quelques-uns~Non|Unbekannt~Ja, viele~Ja, einige~Nein')),
        ('idle-suspected', t('Há suspeita de ociosidade?|Do you suspect idle resources?|¿Sospechas que hay recursos inactivos?|Soupçonnez-vous des ressources inutilisées ?|Vermuten Sie ungenutzte Ressourcen?'),
         ['unknown','yes','no'],'yes',t('Não sei~Sim~Não|Unsure~Yes~No|No lo sé~Sí~No|Je ne sais pas~Oui~Non|Unbekannt~Ja~Nein')),
        ('commitments', t('Uso contratado antecipadamente|Committed usage|Uso contratado por adelantado|Engagement de consommation|Vertraglich gebundene Nutzung'),
         ['none','partial','most'],'partial',t('Nenhum~Parte~Maior parte|None~Some~Most|Ninguno~Parte~La mayoría|Aucun~Une partie~La majorité|Keine~Teilweise~Überwiegend'))]
    for name,label,values,default,labels in options:
        select = ''.join(f'<option value="{value}"'+(' selected' if value == default else '')+'>'+caption+'</option>' for value,caption in zip(values,labels.split('~'),strict=True))
        form += f'<label>{label}<select id="{name}">{select}</select></label>'
    prompts = [
        t('Confira a carga de cada máquina em horários de pico e de baixa.|Check each machine during peak and quiet periods.|Revisa cada máquina en horas punta y de baja demanda.|Vérifiez chaque machine en période de pointe et en période creuse.|Prüfen Sie die Last pro Maschine zu Spitzen- und Nebenzeiten.'),
        t('Confira discos, endereços IP e cópias sem vínculo com servidores.|Check whether disks, IPs and snapshots still have a server owner.|Revisa discos, direcciones IP y copias sin servidor asociado.|Vérifiez les disques, adresses IP et instantanés sans serveur associé.|Prüfen Sie Datenträger, IP-Adressen und Snapshots ohne Serverzuordnung.'),
        t('Registre quem usa cada ambiente e em quais horários.|List the owner and operating hours of each environment.|Anota el responsable y el horario de cada entorno.|Notez le responsable et les horaires de chaque environnement.|Erfassen Sie Zuständigkeit und Betriebszeiten jeder Umgebung.'),
        t('Vincule as linhas sem identificação a uma equipe ou projeto.|Assign untagged charges to a team or project.|Asigna los cargos sin etiqueta a un equipo o proyecto.|Rattachez les frais sans étiquette à une équipe ou à un projet.|Ordnen Sie nicht gekennzeichnete Kosten einem Team oder Projekt zu.'),
        t('Compare o custo de IA por tarefa concluída no mesmo período.|Compare AI spend per completed task over the same period.|Compara el gasto en IA por tarea completada en el mismo periodo.|Comparez le coût de l’IA par tâche terminée sur la même période.|Vergleichen Sie die KI-Kosten je erledigter Aufgabe im selben Zeitraum.'),
        t('Compare o uso estável com os compromissos já contratados.|Compare steady usage with existing commitments.|Compara el uso estable con los compromisos existentes.|Comparez la consommation stable aux engagements en cours.|Vergleichen Sie die Grundlast mit bestehenden Verträgen.'),
        t('Confira as licenças ativas e as datas de renovação.|Check active seats and renewal dates.|Revisa las licencias activas y las fechas de renovación.|Vérifiez les licences actives et les dates de renouvellement.|Prüfen Sie aktive Lizenzen und Verlängerungstermine.')]
    checks = ''.join(f'<li hidden>{v}</li>' for v in prompts)
    headings = t('Nuvem~IA e APIs~Software~Total|Cloud~AI and APIs~Software~Total|Nube~IA y API~Software~Total|Cloud~IA et API~Logiciels~Total|Cloud~KI und APIs~Software~Gesamt').split('~')
    totals = ''.join(f'<tr><th scope="row">{label}</th><td></td><td></td></tr>' for label in headings)
    alts = ''.join(f'<link rel="alternate" hreflang="{lang(c)}" href="{HOST}{route(c)}">\n' for c in LANGS)
    links = ''.join(f'<a href="{route(c)}" lang="{lang(c)}" hreflang="{lang(c)}"'+(' aria-current="page"' if c==code else '')+f'>{n}</a>' for c,n in LANGS.items())
    return f'''<!doctype html>
<html lang="{lang(code)}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} | FinOps · Zion Tech Group</title><meta name="description" content="{intro}">
<link rel="canonical" href="{HOST}{route(code)}">
{alts}<link rel="alternate" hreflang="x-default" href="{HOST}{BASE}">
<link rel="stylesheet" href="/zion-app-network/assets/network-guides.css">
<link rel="stylesheet" href="{BASE}review.css">
<script src="{BASE}review.js" defer></script></head>
<body><a class="skip" href="#main">{t('Ir ao conteúdo|Skip to content|Ir al contenido|Aller au contenu|Zum Inhalt')}</a>
<header><div class="wrap top"><a class="brand" href="/{code}/">Zion Tech Group</a><nav>
<a href="/zion-app-network/projects-{code}.html#p-finops-spend-analyzer">{t('Diretório de apps|App directory|Directorio de aplicaciones|Répertoire des applications|App-Verzeichnis')}</a>
<a href="/{code}/discovery/#dq">{t('Discovery gratuito|Free Discovery|Discovery gratuito|Discovery gratuit|Kostenloses Discovery')}</a></nav></div>
<nav class="wrap languages" aria-label="{t('Idioma|Language|Idioma|Langue|Sprache')}">{links}</nav></header>
<main class="wrap" id="main"><p class="eyebrow">FinOps</p><h1>{title}</h1><p class="lead">{intro}</p>
<details id="task-example" open><summary>{t('Exemplo fictício em reais|Illustrative example in BRL|Ejemplo ficticio en reales|Exemple fictif en réaux|Beispiel in Real')}</summary>
<p>{t('R$ 14 mil de nuvem, R$ 1.800 de IA e R$ 4.500 de software somam R$ 20.300 por mês. Em doze meses iguais, seriam R$ 243.600.|BRL 14,000 in cloud costs, 1,800 in AI and 4,500 in software total BRL 20,300 per month. Twelve identical months would cost BRL 243,600.|14.000 reales de nube, 1.800 de IA y 4.500 de software suman 20.300 al mes. Doce meses iguales costarían 243.600 reales.|14 000 réaux pour le cloud, 1 800 pour l’IA et 4 500 pour les logiciels donnent 20 300 réaux par mois, soit 243 600 sur douze mois identiques.|14.000 Real für Cloud, 1.800 für KI und 4.500 für Software ergeben 20.300 Real im Monat. Bei gleichbleibenden Kosten sind das 243.600 Real im Jahr.')}</p></details>
<div class="review">
<form id="finops-form" hidden autocomplete="off"><h2>{heading}</h2>
<label>{t('Empresa ou projeto (opcional)|Company or project (optional)|Empresa o proyecto (opcional)|Entreprise ou projet (facultatif)|Unternehmen oder Projekt (optional)')}<input id="company" maxlength="90"></label>
<div class="fields">{form}
<label>{t('Servidores|Servers|Servidores|Serveurs|Server')}<input type="number" id="servers" inputmode="numeric" value="35" step="1" min="0" max="10000000" required></label>
<label>{t('Ambientes|Environments|Entornos|Environnements|Umgebungen')}<input type="number" id="environments" inputmode="numeric" value="3" step="1" min="1" max="100000" required></label></div>
<div class="controls"><button type="submit">{t('Gerar relatório|Build report|Crear informe|Créer le bilan|Bericht erstellen')}</button>
<button type="reset">{t('Restaurar exemplo|Reset example|Restaurar ejemplo|Rétablir l’exemple|Beispiel zurücksetzen')}</button></div></form>
<section id="results" tabindex="-1" hidden><h2>{t('Relatório de gastos|Spending report|Informe de gastos|Bilan des dépenses|Ausgabenbericht')}</h2><strong id="context"></strong>
<table><thead><tr><th scope="col">{t('Grupo|Group|Grupo|Poste|Posten')}</th><th scope="col">{t('Mês|Month|Mes|Mois|Monat')}</th><th scope="col">{t('Ano|Year|Año|Année|Jahr')}</th></tr></thead>
<tbody>{totals}</tbody></table>
<p>{t('A projeção anual repete o mês 12 vezes. A lista indica o que conferir. Só o uso medido pode confirmar desperdício.|The annual projection repeats this month 12 times. The checklist flags items to verify. Only usage data can confirm waste.|La proyección anual repite este mes 12 veces. Revisa los puntos indicados. Solo el consumo medido permite confirmar el desperdicio.|La projection annuelle reprend ce mois 12 fois. Vérifiez les points indiqués. Seule la consommation mesurée permet de confirmer le gaspillage.|Die Jahresprojektion setzt zwölf gleiche Monate voraus. Prüfen Sie die Hinweise anhand tatsächlicher Nutzungsdaten.')}</p>
<h3>{t('O que conferir|What to check|Qué revisar|Points à vérifier|Prüfpunkte')}</h3><ul>{checks}</ul>
<p id="empty">{t('Compare com a fatura anterior.|Compare with the previous invoice.|Compara con la factura anterior.|Comparez avec la facture précédente.|Vergleichen Sie mit der letzten Rechnung.')}</p>
<button type="button" id="print">{t('Imprimir ou salvar em PDF|Print or save as PDF|Imprimir o guardar en PDF|Imprimer ou enregistrer en PDF|Drucken oder als PDF speichern')}</button></section>
</div><nav class="more"><a href="/{code}/cloud-cost-estimator/">{t('Estimar custos de nuvem|Estimate cloud costs|Estimar costes de nube|Estimer les coûts cloud|Cloud-Kosten schätzen')}</a>
<a href="/zion-app-network/lab/{code}/ai-finops-suite.html">{t('Simular a conferência da fatura|Time an invoice review|Simular la revisión de la factura|Estimer la durée du contrôle|Zeit für Rechnungsprüfung schätzen')}</a>
<a href="/{'managed-it-health-check/' if code=='pt' else 'managed-it-health-check/'+code+'/'}">{t('Avaliar o suporte de TI|Review IT support|Evaluar el soporte de TI|Évaluer le support informatique|IT-Support prüfen')}</a>
</nav></main></body></html>
'''


if __name__ == '__main__':
    for code in LANGS:
        dest = Path('index.html') if code == 'pt' else Path(code) / 'index.html'
        dest.parent.mkdir(exist_ok=True)
        dest.write_text(render(code))
