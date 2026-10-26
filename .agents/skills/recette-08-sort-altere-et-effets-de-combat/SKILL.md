---
name: recette-08-sort-altere-et-effets-de-combat
description: >-
  Recette de debogage du serveur Alteria (Dofus 2.69) a utiliser quand un ticket presente ces symptomes :  Contient la mecanique, les causes habituelles, les etapes, la preuve a faire et les pieges.
---

# Recette 08 — Un sort d'Altéré est grisé, part sans effet, ou un effet de combat ne fait rien

> Source : `D:\Dofus Osatopia\ia\connaissance\recettes\08-sort-altere-et-effets-de-combat.md` (base de connaissances de l'IA locale, D:\Ia Local Osatopia). Outils utiles : MCP `ia-osatopia` (`chercher_connaissance`, `lire_document`).

*Famille : combat, sorts, effets, Altérés. Fréquence : élevée en août, plus rare depuis. Difficulté pour l'IA locale : élevée. Cette recette sert surtout à préparer le dossier pour Claude.*

## Trois règles avant de chercher
1. **Sur Osatopia, le joueur ne fait pas de dégâts** (105 sorts de classe, un seul à dégâts directs). Toute mesure se fait **sur l'Altéré**. C'est la cause de la moitié des fausses pistes du projet.
2. **Écrire le nombre attendu avant de conclure qu'un effet ne fait rien.** À +2 % par coup, l'effet est dans le bruit des dés avant une vingtaine de coups (le Châtiment a coûté une matinée, ALT-035).
3. **Le robot ne voit pas l'écran.** Un sort grisé, une teinte, une cible choisie par un monstre : seul Nykaro peut en juger, et ça ne laisse aucune trace serveur.

## Symptômes et causes connues
| Symptôme | Cause habituelle | Où vérifier |
|---|---|---|
| **Sort grisé** dans la barre, aucune erreur nulle part | refus **purement client** : le sort porte un `statesCriterion` (`HS=NNNN`) et le lanceur n'a pas l'état ; l'état est posé par le **sort de départ du grade** (`startingSpellId` dans `Monsters.d2o` → `MonsterGrade.StartingSpellLevelId`, lancé par `MonsterFighter.CastInitialSpells`) | `http://127.0.0.1:19000/OneAirAudit/sort?id=<sort>` (contraintes, états), `spell_states`, catégorie `critere_etat` du journal (mode ombre, ALT-039) |
| Le sort part, **rien ne se passe**, les effets suivants sont perdus | un état absent de `spell_states` (`AddState.Apply` sur un record null tuait le lancer entier) ; corrigé, l'état inconnu est ignoré | `SELECT * FROM spell_states WHERE Id = <HS>;` ; `OneAirO2Import.ImportStates` |
| **Invocation qui n'apparaît pas** malgré l'animation | `MonsterGrade.BonusCharacteristics` null (garde-fou posé) ; `UseSummonSlot` à vrai pour un Altéré ; monstre absent des d2o du client (globe violet muet) | `net_error` du journal sur `GameActionFightCastRequestMessage` ; `client/d2o.py` pour le monstre ; race 286 (2.69) et non 248 |
| Sort **mort en plein lancer** | sous-sort manquant (ALT-033), plafond d'empilement perdu (ALT-030), six contraintes de lancer perdues (ALT-032) | `OneAirO2Import` : c'est l'import qui porte ces champs |
| **Effet sans lecteur** (`spell_effect` dans le journal) | pas de `[SpellEffectHandler(EffectsEnum.X)]` dans `Managers/Fights/Cast` (362 lecteurs) | `/OneAirAudit/effets` (manquants et servis), `porteurs?effet=N` (clé `sorts`) |
| Effet écrit mais **jamais appelé** (ALT-024 : 33 effets) | mécanisme présent, pas branché | grep du handler, puis lecture de la résolution des effets |
| Monstres qui **foncent sur le dresseur** au lieu de l'Altéré (ALT-044) | IA de ciblage | `Managers/Fights/AI/OneAirNpcAi.cs` |
| Kroma invoqué en forme normale (ALT-036, **ouvert**) | apparence non rebasée : `Fighter.BaseLook` figé à l'`Initialize`, appeler `OneAirRebaseLook()` avant `UpdateLook()` | `OneAirAlteredex`, `OneAirKromaPaletteData` |
| « Legs du mourant » (ALT-043) : aucun déclencheur « à la mort » ne transmettait | ordre d'exécution à la mort | `Fighter.Die`, déclencheurs |

## Étapes
1. **Rassembler** : id du sort, template et grade de l'Altéré, ce que Nykaro a vu (grisé ? animation ? dégâts ?), et le journal des dégâts si activé (`ONEAIR_JOURNAL_DEGATS=1`, `docker logs giny-world | grep "OneAir/Degats"`).
2. **Lire le sort tel que le serveur le lit** : `/OneAirAudit/sort?id=N` : grades, effets, zones, cibles, déclencheurs, contraintes. Puis vérifier que chaque effet a un porteur dans la plage **26000-28999** (API **et** fichiers `server/init-sql/osatopia-data/o2/*.json`) : sinon c'est du contenu mort (ALT-042), on ferme sans coder.
3. **La mécanique est dans la description du SORT, pas de l'effet** (ALT-031) : lire la description du sort dans les données du client avant de chercher dans le code de l'effet.
4. **Vérifier la chaîne d'états** : critère `HS=` du sort → état posé par le sort de départ du grade → présence dans `spell_states`. Ne **jamais** poser un état à la main avec un `StateBuff` sans handler : ça casse le lancer pour tous les Altérés.
5. **Reproduire mesurablement** : robot mode `alteredegats` (Tapipou 7410, sort « Trompe » 26815, référence 35 PV par coup), ou Nykaro en jeu avec le journal des dégâts. Calculer l'écart attendu avant de lire les chiffres.
6. **Corriger** : dans l'import (`OneAirO2Import`) si c'est une donnée perdue, dans un lecteur `[SpellEffectHandler]` si c'est un effet sans lecteur, dans les buffs (`Managers/Fights/Buffs`, modèles `OneAirProvocationBuff`, `OneAirHealWhenDamagedBuff`) si c'est un déclencheur. Correctif minimal, un fichier.
7. **Preuve en jeu** par Nykaro : sort non grisé, effet mesuré, invocation visible. Sans ça, la fiche reste « branché, pas prouvé ».

## Ce que l'IA locale doit rendre à Claude quand elle ne conclut pas
Le sort lu par l'API (copié), la liste des effets avec « lecteur présent / absent », la chaîne d'états vérifiée en base, la sortie du journal des dégâts, et l'hypothèse la plus probable en une phrase. C'est ce dossier qui fait gagner du temps, pas une tentative de correctif à l'aveugle.

## Références
- `oneair/CLAUDE.md` : « Pièges rencontrés (tous à symptôme trompeur) », « Sorts de classe et passifs », « Un altéré de dresseur EST son dresseur ».
- `alterya-doc/CLAUDE.md` : règles 3 bis, 3 ter, 3 quater ; l'API d'audit.
- Fiches : ALT-024, ALT-030 à ALT-036, ALT-039 à ALT-044 ; journaux `2026-08-13.html`, `2026-08-16.html`, `2026-08-17.html`.
- Code : `Managers/Fights/Cast` (`SpellEffectHandlerAttribute`, `SpellCastHandlerAttribute`), `Managers/Fights/Buffs`, `Managers/Fights/AI/OneAirNpcAi.cs`, `Managers/Alteres/OneAirO2Import.cs`, `OneAirStateCriterions.cs`, `OneAirModsterStateData.cs`.
