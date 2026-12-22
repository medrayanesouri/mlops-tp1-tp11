"""Generate the importable TP07 flow using this installation's deployment UUID."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('deployment_id')
    args = parser.parse_args()
    nodes = [
        {'id': 'tp7-trigger', 'type': 'tab', 'label': "Reentrainer d'un clic", 'disabled': False, 'info': 'TP07 - POST vers le deploiement Prefect local.'},
        {'id': 'tp7-monitor', 'type': 'tab', 'label': 'Surveiller le modele', 'disabled': False, 'info': 'TP07 - inference toutes les 10 s, classes explicites 1 et 0, erreurs journalisees.'},
    ]

    def add(id, type, z, name, x, y, wires, **config):
        nodes.append(dict(id=id, type=type, z=z, name=name, x=x, y=y, wires=wires, **config))

    def debug(id, z, name, x, y):
        add(id, 'debug', z, name, x, y, [], active=True, tosidebar=True, console=False,
            tostatus=True, complete='payload', targetType='msg', statusVal='payload', statusType='auto')

    def change(id, z, name, x, y, wires, value, type='str'):
        add(id, 'change', z, name, x, y, wires,
            rules=[{'t': 'set', 'p': 'payload', 'pt': 'msg', 'to': value, 'tot': type}])

    add('tp7-inject-train', 'inject', 'tp7-trigger', 'Lancer le reentrainement', 170, 140, [['tp7-prefect-http']],
        props=[{'p': 'payload'}], payload='{}', payloadType='json', repeat='', crontab='', once=False, onceDelay=.1)
    add('tp7-prefect-http', 'http request', 'tp7-trigger', 'Prefect : creer une execution', 450, 140, [['tp7-summary']],
        method='POST', ret='obj', paytoqs='ignore', url=f'http://127.0.0.1:4200/api/deployments/{args.deployment_id}/create_flow_run',
        persist=False, senderr=True, headers=[{'keyType':'other','keyValue':'Content-Type','valueType':'other','valueValue':'application/json'}])
    change('tp7-summary', 'tp7-trigger', 'Resume', 700, 140, [['tp7-debug-prefect']],
           "'Execution ' & payload.name & ' creee, etat : ' & payload.state.name", 'jsonata')
    debug('tp7-debug-prefect', 'tp7-trigger', 'Reponse de Prefect', 930, 140)
    payload = json.dumps({'dataframe_records': [{'montant': 8500.0, 'anciennete': 3, 'freq_24h': 9, 'nuit': 1}]})
    add('tp7-inject-monitor', 'inject', 'tp7-monitor', 'Toutes les 10 s', 130, 180, [['tp7-model-http']],
        props=[{'p':'payload'}], payload=payload, payloadType='json', repeat='10', crontab='', once=False, onceDelay=.1)
    add('tp7-model-http', 'http request', 'tp7-monitor', 'Modele : /invocations', 360, 180, [['tp7-switch']],
        method='POST', ret='obj', paytoqs='ignore', url='http://127.0.0.1:8101/invocations', persist=False, senderr=False,
        headers=[{'keyType':'other','keyValue':'Content-Type','valueType':'other','valueValue':'application/json'}])
    add('tp7-switch', 'switch', 'tp7-monitor', 'Fraude predite ?', 600, 180, [['tp7-fraud-message'], ['tp7-debug-normal']],
        property='payload.predictions[0]', propertyType='msg', rules=[{'t':'eq','v':'1','vt':'num'}, {'t':'eq','v':'0','vt':'num'}],
        checkall='true', repair=False, outputs=2)
    change('tp7-fraud-message', 'tp7-monitor', "Message d'alerte", 820, 120, [['tp7-debug-fraud']], 'Transaction suspecte : 8500 MAD la nuit')
    debug('tp7-debug-fraud', 'tp7-monitor', 'Alerte fraude', 1050, 120)
    debug('tp7-debug-normal', 'tp7-monitor', 'Transaction normale', 840, 220)
    add('tp7-catch', 'catch', 'tp7-monitor', "Erreur d'appel", 170, 360, [['tp7-timestamp']], scope=['tp7-model-http'], uncaught=False)
    change('tp7-timestamp', 'tp7-monitor', "Horodater l'incident", 440, 360, [['tp7-debug-service','tp7-write-alert']],
           "$now() & ' ALERTE service du modele indisponible : ' & error.message", 'jsonata')
    debug('tp7-debug-service', 'tp7-monitor', 'Alerte service', 740, 330)
    add('tp7-write-alert', 'file', 'tp7-monitor', 'reports/alertes.log', 760, 410, [],
        filename=str(ROOT / 'reports/alertes.log'), filenameType='str', appendNewline=True,
        createDir=True, overwriteFile='false', encoding='utf8')
    (ROOT / 'nodered/flows.json').write_text(json.dumps(nodes, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print('nodered/flows.json :', len(nodes), 'nodes')


if __name__ == '__main__':
    main()
