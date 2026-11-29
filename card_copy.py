"""Neutral, source-preserving card copy for the 2027 inventory.

The source title remains untouched. This module creates a separate reader-facing
title for every playable row. Rules deliberately avoid inventing conditions.
"""
import re
import unicodedata

# Exact rewrites where the source title has no referent, is a slogan, or uses a
# loaded expression. Keep the political choice, quantities and conditions.
OVERRIDES = {
    "Arrêter l’immigration légale et illégale en reprenant le contrôle de nos frontières.":
        "Mettre fin à l’immigration légale et à l’immigration irrégulière en renforçant les contrôles aux frontières.",
    "Ne plus jamais reproduire le pass « sanitaire ».":
        "Empêcher le retour d’un passe sanitaire.",
    "Couper les financements de la guerre en Ukraine, qui disparaissent dans la corruption.":
        "Arrêter les financements français destinés à l’effort de guerre en Ukraine.",
    "Supprimer l’AME qui soigne les clandestins avec votre argent.":
        "Supprimer l’aide médicale de l’État pour les personnes étrangères en situation irrégulière.",
    "Rétablir le plan Vélo supprimé par la Macronie et porter les investissements à la hauteur des besoins pour assurer la sécurité des cyclistes":
        "Rétablir le plan Vélo et augmenter les investissements destinés à la sécurité des cyclistes.",
    "L’objectif est de mettre un terme à la politique d’immigration massive en revenant à des flux extrêmement limités et en reconduisant aux frontières ceux qui n’ont rien à faire en France.":
        "Réduire fortement les flux d’immigration et reconduire à la frontière les personnes sans droit au séjour.",
    "Consacrer 0,7 % du revenu national brut à une aide publique au développement débarrassée du carcan néolibéral":
        "Consacrer 0,7 % du revenu national brut à une aide publique au développement sans conditions économiques libérales imposées aux pays bénéficiaires.",
    "Municipalisation des VACAF, ALSH, aides BAFA…":
        "Confier aux communes la gestion de plusieurs dispositifs d’aide aux vacances, aux accueils de loisirs et à la formation des animateurs.",
}

PREFIXES = [
    (r"^Suppression de la ", "Supprimer la "),
    (r"^Suppression du ", "Supprimer le "),
    (r"^Suppression des ", "Supprimer les "),
    (r"^Suppression d[’']", "Supprimer "),
    (r"^Création d[’']une ", "Créer une "),
    (r"^Création d[’']un ", "Créer un "),
    (r"^Création de la ", "Créer la "),
    (r"^Renforcement des ", "Renforcer les "),
    (r"^Renforcement de la ", "Renforcer la "),
    (r"^Mise en place d[’']une ", "Mettre en place une "),
    (r"^Mise en place d[’']un ", "Mettre en place un "),
    (r"^Mise en place de la ", "Mettre en place la "),
    (r"^Mise en place des ", "Mettre en place les "),
    (r"^Interdiction des ", "Interdire les "),
    (r"^Augmentation de la ", "Augmenter la "),
    (r"^Augmentation des ", "Augmenter les "),
    (r"^Réduction de la ", "Réduire la "),
    (r"^Réduction des ", "Réduire les "),
    (r"^Baisse de la ", "Réduire la "),
    (r"^Baisse des ", "Réduire les "),
    (r"^Extension du ", "Étendre le "),
    (r"^Extension de la ", "Étendre la "),
    (r"^Généralisation des ", "Généraliser les "),
    (r"^Généralisation de la ", "Généraliser la "),
    (r"^Fin du ", "Mettre fin au "),
]

# Prefer common words to specialist shorthand when the expansion is certain.
TERMS = [
    (r"\bSMIC\b", "salaire minimum (SMIC)"),
    (r"\bRSA\b", "revenu de solidarité active (RSA)"),
    (r"\bAESH\b", "personnels accompagnant les élèves en situation de handicap (AESH)"),
    (r"\bDPE\b", "diagnostic de performance énergétique (DPE)"),
    (r"\bRIC\b", "référendum d’initiative citoyenne (RIC)"),
    (r"\bPMA\b", "procréation médicalement assistée (PMA)"),
    (r"\bAME\b", "aide médicale de l’État (AME)"),
    (r"\bOFB\b", "Office français de la biodiversité (OFB)"),
    (r"\bCSG\b", "contribution sociale généralisée (CSG)"),
    (r"\bPIB\b", "produit intérieur brut (PIB)"),
    (r"\bPAC\b", "politique agricole commune (PAC)"),
    (r"\bOTAN\b", "Organisation du traité de l’Atlantique nord (OTAN)"),
    (r"\bUNRWA\b", "agence de l’ONU pour les réfugiés palestiniens (UNRWA)"),
    (r"\bDGSI\b", "renseignement intérieur français (DGSI)"),
    (r"\bTPE\b", "très petites entreprises (TPE)"),
    (r"\bPME\b", "petites et moyennes entreprises (PME)"),
    (r"\bLLS\b", "logements locatifs sociaux (LLS)"),
    (r"\bSCIC\b", "sociétés coopératives d’intérêt collectif (SCIC)"),
    (r"\bScop\b", "sociétés coopératives et participatives (Scop)"),
    (r"\bpropulsion vélique\b", "propulsion des navires par le vent"),
    (r"bifurcation écologique", "transition écologique"),
]

NEUTRAL = [
    (r"\bnos infrastructures\b", "les infrastructures françaises"),
    (r"\bnotre défense\b", "la défense française"),
    (r"\bnotre dépendance\b", "la dépendance de la France"),
    (r"\bnotre pays\b", "la France"),
    (r"\bnos frontières\b", "les frontières françaises"),
    (r"\bnos forces armées\b", "les forces armées françaises"),
    (r"\bnotre domaine maritime\b", "le domaine maritime français"),
    (r"\bnos soldats\b", "les militaires français"),
    (r"\bnos entreprises\b", "les entreprises françaises"),
    (r"\bnos usines\b", "les usines françaises"),
    (r"\bnotre consommation\b", "la consommation française"),
    (r"\bnos recettes budgétaires\b", "les recettes publiques"),
    (r"\bnos produits du terroir\b", "les produits du terroir français"),
    (r"\bnos capacités productives\b", "les capacités de production françaises"),
    (r"\bnos importations\b", "les importations françaises"),
    (r"\bnos façades maritimes\b", "les côtes françaises"),
    (r"\bnotre production\b", "la production française"),
    (r"\bNous garantirons\b", "Garantir"),
    (r"\bNous augmenterons\b", "Augmenter"),
    (r"\bNous lancerons\b", "Lancer"),
    (r"\bNous défendrons\b", "Défendre"),
    (r"^Nous mettrons fin au ", "Mettre fin au "),
    (r"^Nous investirons\b", "Investir"),
    (r"^Nous favoriserons\b", "Favoriser"),
    (r"^Nous engagerons\b", "Engager"),
    (r"^Nous soutiendrons\b", "Soutenir"),
    (r"^Nous ouvrirons\b", "Ouvrir"),
    (r"^Nous verserons\b", "Verser"),
    (r"^Nous prolongerons\b", "Prolonger"),
    (r"^Nous rendrons\b", "Rendre"),
    (r"^Nous adopterons\b", "Adopter"),
    (r"^Nous viserons\b", "Viser"),
    (r"^Nous déclarerons\b", "Déclarer"),
    (r"^Nous réformerons\b", "Réformer"),
    (r"^Nous déploierons\b", "Déployer"),
    (r"^Nous créerons\b", "Créer"),
    (r"^Nous protégerons\b", "Protéger"),
    (r"^Nous lutterons\b", "Lutter"),
    (r"^Nous encadrerons\b", "Encadrer"),
    (r"^Nous voulons renforcer\b", "Renforcer"),
    (r"^Nous devons imposer une augmentation", "Imposer une augmentation"),
    (r"^Je veux ouvrir", "Ouvrir"),
    (r"^Je veux protéger", "Protéger"),
    (r"^Exigeons L[’']AUGMENTATION", "Augmenter"),
    (r"\bvéritable(s)?\b", ""),
    (r"\bclandestins\b", "personnes étrangères en situation irrégulière"),
]

def card_copy(title: str) -> tuple[str, str]:
    """Return card text and review state. Does not change the source title."""
    if title in OVERRIDES:
        return OVERRIDES[title], "editorial"
    if title.startswith(("Nous garantirons que son prix", "Le coût budgétaire de leur suppression", "où n désigne", "Ses médicaments essentiels.", "Elle doit permettre à l’enfant d’ouvrier", "« Exception agriculturelle » française", "Recentrer le travail des policiers sur leurs vraies missions.", "Protéger les animaux : fin de l’abattage rituel et des massacres inutiles.")):
        return title, "ambiguous"
    t = unicodedata.normalize("NFC", title).strip()
    t = re.sub(r"^\[EUROPE\][. ]*", "", t, flags=re.I)
    t = re.sub(r"\s+", " ", t)
    t = t.replace("“", "« ").replace("”", " »")
    for pattern, replacement in PREFIXES:
        t = re.sub(pattern, replacement, t, flags=re.I)
    for pattern, replacement in NEUTRAL:
        t = re.sub(pattern, replacement, t, flags=re.I)
    for pattern, replacement in TERMS:
        # Avoid expanding twice when the original already spells out the term.
        if replacement.split(" (")[0].casefold() not in t.casefold():
            t = re.sub(pattern, replacement, t)
    t = re.sub(r"\s+([,.;:])", r"\1", t)
    t = re.sub(r"\s+", " ", t).strip()
    if t and t[0].islower():
        t = t[0].upper() + t[1:]
    return t, "normalized" if t != title else "source-unreviewed"
