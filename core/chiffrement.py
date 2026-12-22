"""EF-C1, EF-C5 : AES-256-GCM par enveloppe. La KEK n'est jamais en base."""
import json
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from django.conf import settings


def _chiffrer(cle, clair, contexte):
    nonce = os.urandom(12)
    return nonce + AESGCM(cle).encrypt(nonce, clair, contexte)


def _dechiffrer(cle, bloc, contexte):
    return AESGCM(cle).decrypt(bloc[:12], bloc[12:], contexte)


def sceller(donnees, contexte):
    """Renvoie (clé de données chiffrée, données chiffrées)."""
    dek = AESGCM.generate_key(bit_length=256)
    return (_chiffrer(settings.KEK, dek, contexte),
            _chiffrer(dek, json.dumps(donnees).encode(), contexte))


def ouvrir(dek_chiffree, bloc, contexte):
    dek = _dechiffrer(settings.KEK, bytes(dek_chiffree), contexte)
    return json.loads(_dechiffrer(dek, bytes(bloc), contexte))
