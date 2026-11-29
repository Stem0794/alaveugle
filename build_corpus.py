"""Build the dated, attributed corpus from two open licensed public datasets.

Ratio 2027 is the base for each candidate. Swipe Your President supplies the
larger 2027 inventory for Lisnard and Philippe and the missing Egger program.
No older program is silently presented as a 2027 commitment.
"""
import csv
import hashlib
import json
from urllib.parse import urlparse
from collections import Counter
from pathlib import Path
from card_copy import card_copy

ROOT = Path(__file__).parent
ratio = json.loads((ROOT / 'ratio2027-source.json').read_text())
with (ROOT / 'swipe2027-source.csv').open(encoding='utf-8-sig', newline='') as f:
    swipe = list(csv.DictReader(f))
presi = json.loads((ROOT / 'presitracker-source.json').read_text())
presi_themes = {t['key']: t['name'] for t in presi['themes']}

REPLACE = {'philippe': 'edouard-philippe', 'lisnard': 'david-lisnard'}
SWIPE_ONLY = {'clara-egger'}
items = []
for p in ratio['propositions']:
    if p['candidatId'] in REPLACE:
        continue
    current = p.get('programmeAnnee') is None
    items.append({
        'id': 'ratio:' + p['id'], 'candidateId': p['candidatId'],
        'candidate': p['candidat'], 'party': p['parti'],
        'theme': p['theme'], 'title': p['titre'].strip(),
        'detail': (p.get('texte') or '').strip() if p.get('texte') != p['titre'] else '',
        'url': p['passageSource']['url'], 'reference': p['passageSource'].get('repere') or '',
        'checked': p['passageSource'].get('controleLe') or '',
        'source': p['sourceLibelle'], 'dataset': 'Ratio 2027',
        'period': '2027' if current else str(p['programmeAnnee']),
    })
for p in swipe:
    if p['identifiant_candidat'] not in set(REPLACE.values()) | SWIPE_ONLY:
        continue
    candidate_id = {v: k for k, v in REPLACE.items()}.get(p['identifiant_candidat'], 'egger')
    items.append({
        'id': 'swipe:' + p['identifiant_candidat'] + ':' + p['code_theme'] + ':' + p['numero'],
        'candidateId': candidate_id, 'candidate': p['candidat'],
        'party': {'philippe': 'Horizons', 'lisnard': 'Nouvelle Énergie', 'egger': 'Solution démocratique'}[candidate_id],
        'theme': p['theme'], 'title': p['mesure'].strip(),
        'detail': p['detail'].strip(), 'url': p['source_url'],
        'reference': p['titre_programme'] + (' · mesure ' + p['numero'] if p['numero'] else ''),
        'checked': '2026-11-25', 'source': p['titre_programme'],
        'dataset': 'Swipe Your President', 'period': '2027',
    })

# Supplement candidates whose current published program is missing from the
# two inventories above. These source domains belong to campaign/party pages.
# Retired candidacies, 2022 RN/UPR programs, and press-only summaries stay out.
SUPPLEMENTS = {
    'dupontaignan': ('dupont-aignan', {'www.debout-la-france.fr'}),
    'cazeneuve': ('cazeneuve', {'www.la-convention.fr'}),
    'bouamrane': ('bouamrane', {'www.karimbouamrane2027.org'}),
    'dubuisson': ('dubuisson', {'dubuisson2027.fr'}),
    'durif': ('durif', {'elvita2027.com'}),
    'herlin': ('herlin', {'www.herlin27.fr'}),
    'legendre': ('legendre', {'docs.google.com', 'www.anousmaintenant.fr'}),
    'mlekuz': ('mlekuz', {'trajectoire2027.fr'}),
    'revillondapreval': ('revillondapreval', {'2027.odanie.org'}),
    'saforcada': ('saforcada', {'www.lappelaupeuple.fr'}),
}
for c in presi['candidates']:
    if c['id'] not in SUPPLEMENTS:
        continue
    target, domains = SUPPLEMENTS[c['id']]
    for m in c['measures']:
        if m.get('kind') != 'programme' or m.get('status') != 'active':
            continue
        sources = [presi['sources'][sid] for sid in m.get('sourceIds', []) if sid in presi['sources']]
        source = next((s for s in sources if urlparse(s['url']).netloc in domains), None)
        if not source:
            continue
        items.append({
            'id': 'presi:' + c['id'] + ':' + m['id'],
            'candidateId': target, 'candidate': c['firstName'] + ' ' + c['lastName'],
            'party': c['party'], 'theme': presi_themes.get(m.get('themeKey'), 'Autre'),
            'title': m['title'].strip(), 'detail': m.get('detail', '').strip(),
            'url': source['url'], 'reference': source.get('title') or '',
            'checked': m.get('lastChanged') or '', 'source': source.get('title') or '',
            'dataset': 'PresiTracker2027', 'period': '2027',
        })

# Primary pages published after or omitted by the open inventories above.
# Each line here is an editorial paraphrase with a direct official source.
BECHT = 'https://becht2027.fr/projet-france/les-5-refondations/'
RN = 'https://www.marinelepen.com/actualites/marine-le-pen-presente-sa-reforme-pour-reparer-le-systeme-de-retraites'
RN_HOUSING = 'https://marinelepen.com/actualites/liberer-la-construction-au-grand-oral-de-la-construction-marine-le-pen-presente-son-plan-pour-le-logement'
LFI_WOMEN = 'https://melenchon2027.fr/actualites/communique/la-france-insoumise-publie-son-plan-pour-construire-une-societe-feministe-et-emancipatrice/'
CHEVE = 'https://www.lafranceadulte.fr/projet/resume-projet-la-france-adulte.pdf'
EXTRAS = [
    ('becht','Olivier Becht','Sans étiquette','Énergie','Développer les carburants de synthèse décarbonés pour sortir des énergies fossiles.',BECHT+'refondation-energie/'),
    ('becht','Olivier Becht','Sans étiquette','Protection sociale','Remplacer l’assurance sociale par un contrat universel couvrant les risques tout au long de la vie.',BECHT+'refondation-sociale/'),
    ('becht','Olivier Becht','Sans étiquette','Travail','Créer un contrat de travail unique transférable d’un employeur à l’autre, avec un revenu jamais inférieur au SMIC.',BECHT+'refondation-sociale/'),
    ('becht','Olivier Becht','Sans étiquette','Famille','Verser des allocations familiales dès le premier enfant et développer les crèches et services périscolaires gratuits.',BECHT+'refondation-sociale/'),
    ('becht','Olivier Becht','Sans étiquette','Éducation','Repenser la formation des enseignants et revaloriser leur salaire.',BECHT+'refondation-sociale/'),
    ('becht','Olivier Becht','Sans étiquette','Éducation','Créer un prêt étudiant garanti par l’État.',BECHT+'refondation-sociale/'),
    ('becht','Olivier Becht','Sans étiquette','Santé','Garantir un médecin traitant et une pharmacie à moins de 30 minutes du domicile.',BECHT+'refondation-sante/'),
    ('becht','Olivier Becht','Sans étiquette','Santé','Fusionner cinq agences sanitaires dans un secrétariat d’État à la santé publique.',BECHT+'refondation-sante/'),
    ('becht','Olivier Becht','Sans étiquette','Sécurité','Créer des centres de redressement encadrés par d’anciens militaires, où les délinquants travaillent pour réparer.',BECHT+'refondation-securite/'),
    ('becht','Olivier Becht','Sans étiquette','Justice','Fixer à 18 mois au maximum le délai de jugement d’une affaire par niveau d’instance.',BECHT+'refondation-securite/'),
    ('becht','Olivier Becht','Sans étiquette','Démocratie','Reconnaître le vote blanc et instaurer un référendum d’initiative citoyenne.',BECHT+'refondation-democratique-territoriale/'),
    ('becht','Olivier Becht','Sans étiquette','Territoires','Donner aux collectivités une autonomie accrue pour réglementer et financer leurs compétences.',BECHT+'refondation-democratique-territoriale/'),
    ('becht','Olivier Becht','Sans étiquette','Industrie','Soutenir les grandes priorités technologiques par le programme DEF-I-TECH.',BECHT+'refondation-energie/'),
    ('lepen','Marine Le Pen','Rassemblement national','Retraites','Abroger la réforme des retraites de 2023 au 1er janvier 2028.',RN),
    ('lepen','Marine Le Pen','Rassemblement national','Retraites','Tenir compte de l’âge du premier emploi stable dans les paramètres de départ à la retraite.',RN),
    ('lepen','Marine Le Pen','Rassemblement national','Retraites','Valider un trimestre après trois mois de travail à mi-temps.',RN),
    ('lepen','Marine Le Pen','Rassemblement national','Retraites','Limiter à quatre les trimestres validés pendant le chômage sans cotisation, avec des trimestres supplémentaires pour les seniors.',RN),
    ('lepen','Marine Le Pen','Rassemblement national','Retraites','Exiger au moins 160 trimestres pour liquider sa retraite, avec une décote de 2,5 % par trimestre manquant.',RN),
    ('lepen','Marine Le Pen','Rassemblement national','Retraites','Exempter de cotisations retraite et chômage les salariés ayant tous leurs droits et continuant à travailler.',RN),
    ('lepen','Marine Le Pen','Rassemblement national','Retraites','Indexer toutes les pensions de retraite pendant cinq ans.',RN),
    ('lepen','Marine Le Pen','Rassemblement national','Retraites','Porter de 10 à 12 % la majoration de pension pour trois enfants pour les mères concernées à partir de 2028.',RN),
    ('lepen','Marine Le Pen','Rassemblement national','Retraites','Créer un pilier obligatoire de retraite par capitalisation géré par la Caisse des dépôts.',RN),
    ('lepen','Marine Le Pen','Rassemblement national','Retraites','Permettre d’utiliser le capital de retraite pour garantir un prêt immobilier ou financer une formation.',RN),
    ('lepen','Marine Le Pen','Rassemblement national','Logement','Abroger les lois SRU et ZAN qui encadrent la construction et l’urbanisme.',RN_HOUSING),
    ('lepen','Marine Le Pen','Rassemblement national','Logement','Maintenir le DPE comme information sans interdire la location sur ce critère.',RN_HOUSING),
    ('lepen','Marine Le Pen','Rassemblement national','Logement','Mettre du foncier public à disposition des constructeurs en échange de logements à loyer modéré.',RN_HOUSING),
    ('lepen','Marine Le Pen','Rassemblement national','Logement','Transformer des bureaux vides en logements destinés notamment aux étudiants et aux locataires.',RN_HOUSING),
    ('lepen','Marine Le Pen','Rassemblement national','Logement','Viser la construction de 100 000 logements sociaux par an.',RN_HOUSING),
    ('lepen','Marine Le Pen','Rassemblement national','Logement','Supprimer les normes françaises de construction plus strictes que le minimum européen.',RN_HOUSING),
    ('melenchon','Jean-Luc Mélenchon / LFI','La France insoumise','Droits des femmes','Prendre en charge à 100 % par la Sécurité sociale un parcours de soins en psychotraumatisme pour les victimes de violences sexuelles.',LFI_WOMEN),
    ('melenchon','Jean-Luc Mélenchon / LFI','La France insoumise','Droits des femmes','Former obligatoirement les professionnels de la santé, de la police, de la justice, de l’éducation et du social en contact avec les victimes.',LFI_WOMEN),
    ('melenchon','Jean-Luc Mélenchon / LFI','La France insoumise','Travail','Créer de nouveaux droits sociaux pour les salariées victimes de violences conjugales.',LFI_WOMEN),
    ('cheve','Joël Chevé','La France adulte','Démocratie','Créer un outil de remontée citoyenne permettant à chacun d’exprimer un avis sans seuil minimal de signatures.',CHEVE),
    ('cheve','Joël Chevé','La France adulte','Contrôle public','Permettre aux citoyens de signaler et contrôler a posteriori les actes des forces publiques.',CHEVE),
    ('cheve','Joël Chevé','La France adulte','Démocratie','Permettre aux citoyens de poser directement des questions aux dirigeants.',CHEVE),
    ('cheve','Joël Chevé','La France adulte','Démocratie','Permettre à chacun de proposer une amélioration au gouvernement via l’outil de remontée citoyenne.',CHEVE),
    ('cheve','Joël Chevé','La France adulte','Administration','Créer un guichet de demandes administratives pour orienter les citoyens vers l’institution compétente.',CHEVE),
    ('cheve','Joël Chevé','La France adulte','Droits','Permettre aux citoyens de faire valoir leurs droits via l’outil de remontée citoyenne.',CHEVE),
    ('cheve','Joël Chevé','La France adulte','Démocratie','Permettre aux citoyens de formuler une remarque sur une décision publique.',CHEVE),
]
for i, (cid, name, party, theme, title, url) in enumerate(EXTRAS, 1):
    items.append({
        'id': 'primary:' + cid + ':' + hashlib.sha1((title + url).encode()).hexdigest()[:12], 'candidateId': cid, 'candidate': name,
        'party': party, 'theme': theme, 'title': title, 'detail': '',
        'url': url, 'reference': 'Publication officielle 2026', 'checked': '2026-11-28',
        'source': 'Publication du candidat ou de son parti', 'dataset': 'Lecture de la source primaire',
        'period': '2027',
    })

# The short title in Ratio is sometimes cut mid-sentence. Its full text is
# already in the same record; use it when it starts with the displayed title.
for item in items:
    if item['title'].endswith(('…', '...')) and item['detail']:
        stem = item['title'].rstrip('.…').rstrip()
        if item['detail'].startswith(stem) and len(item['detail']) > len(item['title']):
            item['title'] = item['detail']

# The official 28-page project lists fifty numbered proposals. We paraphrase
# each numbered item separately, retaining its number and the original PDF.
LEMAIRE_PDF = 'https://www.uneautrefrance.fr/_files/ugd/96b22b_cf7b4dbfd1fa46a685609cde240ff452.pdf'
LEMAIRE_POINTS = [
    ('Sécurité','Créer une infraction pour le recrutement de mineurs par les réseaux de drogue et des peines courtes exécutées immédiatement.'),
    ('Sécurité','Poursuivre la politique contre le séparatisme islamiste.'),
    ('Immigration','Expulser les étrangers ayant participé à des manifestations violentes en France, y compris les mineurs isolés.'),
    ('Sécurité','Rétablir des peines automatiques pour les agressions contre les forces de l’ordre.'),
    ('Sécurité','Investir dans les équipements des forces de l’ordre et rénover casernes et commissariats.'),
    ('Environnement','Fusionner les services de contrôle environnemental, dont l’OFB, en une gendarmerie de l’environnement.'),
    ('Justice','Numériser les procédures judiciaires et permettre le croisement des données utiles aux autorités publiques.'),
    ('Justice','Abroger la loi pénale de 2014 et permettre au ministre de la Justice de donner des instructions individuelles aux procureurs.'),
    ('Justice','Augmenter le nombre d’officiers de police judiciaire et améliorer leur carrière.'),
    ('Justice','Construire 15 000 places de prison supplémentaires, en priorité dans les maisons d’arrêt.'),
    ('Justice','Développer la conciliation pénale dans les villes moyennes et les quartiers.'),
    ('Immigration','Décider un moratoire d’un an sur les flux migratoires pour élaborer une charte de l’immigration.'),
    ('Gouvernement','Réduire le gouvernement à dix ministères.'),
    ('Gouvernement','Nommer auprès du Premier ministre un responsable unique du déploiement de l’intelligence artificielle dans l’État.'),
    ('Gouvernement','Fermer les palais accueillant les ministères et installer les ministres dans des lieux de travail plus simples.'),
    ('Gouvernement','Donner aux ministres le pouvoir de nommer et révoquer les dirigeants de leurs administrations.'),
    ('Fonction publique','Imposer la démission de la haute fonction publique aux hauts fonctionnaires qui deviennent candidats ou ministres.'),
    ('Budget','Donner au ministre des Finances rang de vice-Premier ministre et un droit de veto sur les dépenses proposées.'),
    ('Institutions','Inscrire dans la Constitution le domaine réservé du président, centré sur la défense et les affaires étrangères.'),
    ('Institutions','Renforcer le Premier ministre dans la recherche de majorités parlementaires et les négociations européennes.'),
    ('Institutions','Supprimer le 49.3 et instaurer une motion de censure constructive.'),
    ('Parlement','Réduire le nombre de députés de 577 à 400 et consacrer la moitié du temps parlementaire au contrôle des lois.'),
    ('Budget','Réduire de 70 à 30 jours l’examen du budget et encadrer le droit d’amendement budgétaire.'),
    ('Territoires','Donner aux collectivités une autonomie normative et fiscale accrue.'),
    ('Territoires','Réduire les échelons administratifs à l’État, aux régions et au bloc communal, en fusionnant départements et régions.'),
    ('Démocratie','Créer un référendum d’initiative citoyenne déclenché par un million de soutiens.'),
    ('Fiscalité','Permettre aux citoyens de flécher 10 % de leurs impôts vers les politiques publiques de leur choix.'),
    ('Travail','Viser un salaire net médian de 4 000 € par mois en réduisant la dépense sociale et les charges.'),
    ('Travail','Simplifier la fiche de paie à quinze lignes pour rendre visibles salaire, impôts et protection sociale.'),
    ('Chômage','Limiter à douze mois l’indemnisation du chômage des moins de 55 ans et plafonner son montant au salaire médian.'),
    ('Entreprises','Créer un livret d’investissement orientant l’épargne vers les PME locales, sans garantie du capital.'),
    ('Fiscalité','Supprimer les deux tiers des niches fiscales et affecter les recettes aux baisses de charges et d’impôts de production.'),
    ('Entreprises','Proposer dix ans de fiscalité à 0 % sous conditions aux entreprises de haute technologie qui s’implantent en France.'),
    ('Fiscalité','Inscrire la stabilité fiscale dans la Constitution.'),
    ('Investissements','Lancer de grands travaux pour l’eau, le nucléaire, le ferroviaire, les semi-conducteurs, l’IA et le logement.'),
    ('Climat','Adopter un plan d’adaptation climatique sur dix ans confié aux régions.'),
    ('Entreprises','Simplifier les codes du travail, de l’environnement et de la construction sous six mois, puis les soumettre à référendum.'),
    ('Industrie','Supprimer la Commission nationale du débat public et raccourcir les délais d’autorisation des usines.'),
    ('Logement','Étendre le bail réel solidaire et diviser par deux le temps d’obtention d’un permis de construire.'),
    ('Logement','Créer un prêt immobilier garanti par l’État pour les moins de trente ans.'),
    ('Famille','Exonérer d’impôt sur le revenu les familles d’au moins trois enfants sous un plafond de ressources.'),
    ('Services publics','Rénover les services d’urgence hospitaliers ainsi que les établissements scolaires et universitaires qui en ont besoin.'),
    ('Fonction publique','Réserver l’emploi à vie dans la fonction publique aux fonctions régaliennes.'),
    ('Éducation','Donner aux chefs d’établissement scolaire la liberté de recruter et remplacer leurs enseignants.'),
    ('Éducation','Remplacer les concours de recrutement des enseignants par une école de formation et rendre leur formation continue obligatoire.'),
    ('Petite enfance','Garantir une offre de garde collective dès l’âge d’un an aux familles qui la souhaitent.'),
    ('Santé','Donner une pleine autonomie aux établissements hospitaliers.'),
    ('Santé','Rendre obligatoire et gratuit un bilan de santé complet à partir de cinquante ans.'),
    ('Santé','Réduire le remboursement des arrêts maladie de courte durée et imposer le choix d’un médecin traitant pour un an.'),
    ('Territoires','Ouvrir des formations d’ingénieur et des services de soins dans les villes moyennes.'),
]
assert len(LEMAIRE_POINTS) == 50
for number, (theme, title) in enumerate(LEMAIRE_POINTS, 1):
    items.append({
        'id': f'primary:lemaire:{number}', 'candidateId': 'lemaire',
        'candidate': 'Bruno Le Maire', 'party': 'Une autre France (projet personnel)',
        'theme': theme, 'title': title, 'detail': '',
        'url': LEMAIRE_PDF, 'reference': f'Le Projet, proposition {number}',
        'checked': '2026-11-28', 'source': 'Le Projet — 50 propositions, novembre 2026',
        'dataset': 'Lecture de la source primaire', 'period': '2027',
    })
LEMAIRE_ADDITIONS = [
    ('Fiscalité','Porter de 20 à 30 % la contribution minimale sur les revenus fiscaux de référence supérieurs à 500 000 €.'),
    ('Fiscalité','Prélever exceptionnellement les patrimoines immobiliers en France supérieurs à 10 millions d’euros.'),
    ('Fiscalité','Prélever exceptionnellement les patrimoines dépassant un milliard d’euros.'),
    ('Retraites','Désindexer les pensions de retraite, à l’exception des plus petites.'),
    ('Fiscalité','Désindexer le barème de l’impôt sur le revenu.'),
    ('Fonction publique','Geler les recrutements publics, sauf dans les fonctions régaliennes et les métiers de soin.'),
    ('Prestations','Désindexer les prestations sociales.'),
    ('Europe','Demander une réduction annuelle de 5 milliards d’euros de la contribution française à l’Union européenne.'),
    ('Budget','Inscrire une règle d’or d’équilibre des finances publiques dans la Constitution, avec des exceptions de sécurité nationale.'),
    ('Retraites','Prendre comme point de départ de la négociation un âge de référence à 65 ans.'),
    ('Retraites','Développer une retraite par capitalisation avec un pilier facultatif.'),
    ('Retraites','Libérer entièrement le cumul entre emploi et retraite.'),
    ('Europe','Construire une fédération européenne resserrée autour de six États.'),
]
for number, (theme, title) in enumerate(LEMAIRE_ADDITIONS, 1):
    items.append({
        'id': f'primary:lemaire:extra:{number}', 'candidateId': 'lemaire',
        'candidate': 'Bruno Le Maire', 'party': 'Une autre France (projet personnel)',
        'theme': theme, 'title': title, 'detail': '', 'url': LEMAIRE_PDF,
        'reference': 'Le Projet — mesures préliminaires et orientations',
        'checked': '2026-11-28', 'source': 'Le Projet, novembre 2026',
        'dataset': 'Lecture de la source primaire', 'period': '2027',
    })

assert len(items) == len({p['id'] for p in items})
assert all(p['title'] and p['url'].startswith('https://') for p in items)
assert len(items) > 5000

candidates = []
counts = Counter(p['candidateId'] for p in items if p['period'] == '2027')
old_counts = Counter(p['candidateId'] for p in items if p['period'] != '2027')
for c in ratio['candidats']:
    candidates.append({
        'id': c['id'], 'name': c['nom'], 'party': c['parti'],
        'status': c['statut'], 'site': c.get('siteOfficiel') or '',
        'program': c.get('programmeOfficiel') or '',
        'currentCount': counts[c['id']], 'archiveCount': old_counts[c['id']],
    })
for c in presi['candidates']:
    if c['id'] not in SUPPLEMENTS:
        continue
    target, _ = SUPPLEMENTS[c['id']]
    if any(x['id'] == target for x in candidates):
        continue
    candidates.append({
        'id': target, 'name': c['firstName'] + ' ' + c['lastName'],
        'party': c['party'], 'status': c['status'],
        'site': c.get('websiteUrl') or '', 'program': c.get('websiteUrl') or '',
        'currentCount': counts[target], 'archiveCount': 0,
    })
for c in presi['candidates']:
    if c['id'] in SUPPLEMENTS:
        target, _ = SUPPLEMENTS[c['id']]
        row = next(x for x in candidates if x['id'] == target)
        row['currentCount'] = counts[target]
        if not row['program']:
            row['program'] = c.get('websiteUrl') or ''
candidates.append({
    'id': 'lemaire', 'name': 'Bruno Le Maire',
    'party': 'Une autre France (projet personnel)',
    'status': 'Candidature non déclarée',
    'site': 'https://www.uneautrefrance.fr/', 'program': LEMAIRE_PDF,
    'currentCount': counts['lemaire'], 'archiveCount': 0,
})
for row in candidates:
    if row['id'] == 'becht':
        row['program'] = 'https://becht2027.fr/le-livre/'
    elif row['id'] == 'lepen':
        row['program'] = RN
    elif row['id'] == 'cheve':
        row['program'] = CHEVE
egger = next(c for c in candidates if c['id'] == 'egger')
egger.update(
    program='https://solutiondemocratique.fr/wp-content/uploads/2026/11/Programme-de-Solution-Democratique-a-lelection-presidentielle-2027.pdf',
    currentCount=counts['egger'],
)
canonical_party = {c['id']: c['party'] for c in candidates}
for item in items:
    item['party'] = canonical_party[item['candidateId']]
    if item['period'] == '2027':
        item['cardTitle'], item['cardReview'] = card_copy(item['title'])

out = {
    'generated': '2026-11-28', 'ratioGenerated': ratio['genereLe'],
    'scope': 'Propositions publiées et relevées à cette date ; les programmes antérieurs sont séparés.',
    'credits': [
        {'name': 'Ratio 2027', 'url': 'https://www.ratio2027.fr/donnees/', 'license': 'Licence Ouverte 2.0'},
        {'name': 'Swipe Your President', 'url': 'https://www.data.gouv.fr/datasets/programmes-presidentielle-2027-qui-a-publie-son-programme-quand-et-les-mesures-par-theme-swipe-your-president', 'license': 'Licence Ouverte 2.0'},
        {'name': 'PresiTracker2027', 'url': 'https://www.data.gouv.fr/datasets/presidentielle-2027-candidatures-programmes-mesure-par-mesure-et-sondages-presitracker2027', 'license': 'Licence Ouverte 2.0'},
    ],
    'candidates': candidates, 'items': items,
}
(ROOT / 'dist' / 'corpus.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')))
print('current', sum(p['period'] == '2027' for p in items), 'archive', sum(p['period'] != '2027' for p in items), 'candidates', len(candidates))
