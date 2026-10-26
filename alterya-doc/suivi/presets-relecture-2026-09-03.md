# Équipements rapides — relecture du 3 septembre 2026

Relecture du code des préréglages **après** leur mise en production, une fois les bugs
signalés en direct corrigés. Rien de ce qui suit n'est déployé : **à traiter à froid**.

**Aucun chemin de duplication ni de destruction d'objet n'a été trouvé.** Les garde-fous
tiennent : emplacement 31 (croquette) écarté aux trois endroits, pile coupée sans désync,
échanges bloqués (`Busy`), record conforme à l'ORM, exception du handler rattrapée.

## Ce qui coûte quelque chose au joueur — à faire en premier

### 1. Un équipement REFUSÉ détruit quand même le puits de forgemagie
`Inventory.SetItemPosition(int uid, …)` (lignes 804-827) fait
`OneAirSmithmagicPool.Set(uid, 0)` **inconditionnellement** dès que
`position != NOT_EQUIPED`, alors que la surcharge privée peut sortir par six `return`
silencieux (niveau, critères, prysmaradite ou Dofus en double, `CheckStacks`, item null).
Le joueur perd un puits payé en runes **sans avoir rien équipé**.

Aggravant pour les préréglages : les critères sont évalués sur un **état intermédiaire** —
une pièce qui exige de la Force peut être refusée parce que la pièce qui la donne n'est pas
encore posée, et l'ordre d'application est arbitraire (celui de `GetEquipedItems()` au moment
de la photo).

Correction minimale — ne vider le puits que si l'objet occupe vraiment la position :
```csharp
if (position != NOT_EQUIPED && GetItem(uid)?.PositionEnum == position)
    OneAirSmithmagicPool.Set(uid, 0);
```

**Ce défaut n'appartient pas aux préréglages** : il vaut pour tout équipement refusé.

### 2. Le joueur reçoit « tout va bien » sur un équipement à moitié posé
Corollaire : `SetItemPosition` ne rendant rien, la liste des manquants reste vide.
Vérifier après coup est la seule façon d'avoir un compte juste — et ça ouvre la porte à une
seconde passe sur les seules pièces refusées, qui réglerait le problème d'ordre des critères.

## Les autres, par gravité

3. **Deux objets qui échangent de place sont tous deux déclarés introuvables.** Anneaux
   portés croisés : la garde `Occupe` exclut chacun au profit de l'autre, le préréglage ne
   fait rien et accuse le joueur. N'appliquer `Occupe` qu'aux positions **déjà satisfaites**.
4. **La sauvegarde simple peut effacer une équipe d'altérés** : `HandleIconPresetSaveRequest`
   passe `type: 0` en dur et écrase le type d'un préréglage existant. Passer `-1` et
   n'écrire le type que s'il est ≥ 0.
5. **Un altéré rendu à l'état d'objet puis vendu revient dans l'équipe** : `Alteredex.Equip`
   ne vérifie pas la possession. Filtrer sur les sorts réellement appris.
6. **Collision d'identifiant** si deux joueurs enregistrent au même instant (`NextId()` =
   `Max + 1`, et l'ORM lève sur doublon). Un verrou autour de `NextId()` → `AddNow()`.
7. **Un nom trop long fige la persistance en silence** : `Name` est un `VARCHAR(255)` et le
   champ protocole va jusqu'à 65 535 octets. Tronquer à 40.
8. **Supprimer un préréglage laisse son raccourci orphelin**, et comme les identifiants sont
   réattribués au plus petit libre, l'ancienne icône finit par pointer un AUTRE préréglage.
   Retirer les raccourcis de ce préréglage dans `Delete`.
9. Cosmétique : garder contre un GId ≥ 32768 (la sérialisation lève sur un négatif), et côté
   altérés les manquants transportent des **ids de sort** dans un message que le client lit
   comme des ids d'objet — il affiche un nom sans rapport.

## Reste ouvert par ailleurs

- **Retirer un préréglage de la barre** : correction plausible déployée, non prouvée. Une
  trace `[OneAir/Raccourci]` est en place — au prochain signalement, le journal dira si le
  serveur a bien le raccourci.
