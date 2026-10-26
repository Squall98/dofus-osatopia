#!/usr/bin/env python3
"""Genere toutes les fiches de module, une par une, avec l'IA locale (Ollama, osatopia-coder).
Relancable : saute les fiches deja presentes dans connaissance/modules/.
Journal : outils/generation-fiches.log
"""
import subprocess, sys, time, pathlib

ICI = pathlib.Path(__file__).parent
SORTIE = pathlib.Path(r"D:\Dofus Osatopia\ia\connaissance\modules")
W = "Servers/Giny.World/"

# nom, dossiers (virgules), tables connues, fiches de bug liees, note de contexte
MODULES = [
    ("combat-moteur", W + "Managers/Fights",
     "aucune table : les combats vivent en memoire ; challenges pour les defis",
     "ALT-002, ALT-027, ALT-044, DOF-013",
     "Dossier tres large : ne decrire que le coeur (Fight, Fighter, Timeline, resultats, butin). Cast, Buffs, AI et Challenges ont leur propre fiche."),
    ("combat-cast-et-effets-de-sort", W + "Managers/Fights/Cast," + W + "Managers/Effects",
     "spells, spell_levels, spell_states, spell_variants, effects",
     "ALT-024, ALT-030, ALT-031, ALT-032, ALT-033, ALT-034, ALT-035, ALT-039, ALT-043",
     "362 gestionnaires [SpellEffectHandler]. Expliquer comment un effet est resolu et ou logger un effet sans lecteur."),
    ("combat-buffs-et-etats", W + "Managers/Fights/Buffs", "spell_states",
     "ALT-035, ALT-040, ALT-041, ALT-042", ""),
    ("combat-ia-et-challenges", W + "Managers/Fights/AI," + W + "Managers/Fights/Challenges", "challenges",
     "ALT-044, DOF-016, DOF-031, DOF-045", "L'IA des monstres et celle des Alteres de dresseur (OneAirNpcAi)."),
    ("alteres-coeur", W + "Managers/Alteres," + W + "Records/Alteres",
     "alteres_templates (301), characters_alteres, characters_alteres_deck, alteres_breeding, alteres_evolutions, alteres_zones, alteres_events, oneair_compagnons",
     "ALT-016, ALT-019, ALT-020, ALT-029, ALT-036",
     "Se concentrer sur : manager, templates, deck/equipe, XP, IV, eveil, couveuse, mobedex, kroma. Les imports O1/O2 et le hub sont dans deux autres fiches."),
    ("alteres-import-et-sorts", W + "Managers/Alteres", "spells, spell_levels, spell_states, alteres_templates",
     "ALT-030, ALT-032, ALT-033, ALT-039",
     "Ne traiter QUE OneAirO1Import, OneAirO2Import, OneAirStateCriterions, OneAirModsterPassiveData, OneAirModsterStateData, OneAirSpellCategorizer, OneAirCroquetteSpells."),
    ("alteres-monde-et-progression", W + "Managers/Alteres," + W + "Managers/Alterations," + W + "Records/Alterations",
     "oneair_season, oneair_songes, oneair_reliques, oneair_dofus_ascension, alterations, alteration_categories, character_alterations, starter_choice",
     "ALT-029",
     "Ne traiter QUE hub, portes du hub, PNJ de depart, apparitions (spawns), saison, songes, reliques, economie Osatons, Tempotons/alterations, Dofus d'Alteria, niveau spectral, voyages."),
    ("criteres", W + "Managers/Criterions", "", "", "Les criteres (conditions) evalues sur un personnage : quetes, dialogues, objets, sorts (HS=, PO=)."),
    ("objets", W + "Managers/Items," + W + "Records/Items",
     "items (19714), character_items, item_sets, weapons, living_objects, bank_items, initial_items",
     "ALT-005, ALT-010, DOF-020, DOF-024, DOF-046",
     "Expliquer le dispatch d'utilisation ([ItemUsageHandler]) et les effets d'equipement ([ItemEffect]), et ou tombe un objet sans handler."),
    ("entites-personnages-monstres-pnj", W + "Managers/Entities," + W + "Managers/Monsters," + W + "Managers/Npcs",
     "characters, monsters (4595), monster_spawns, monster_static_spawns, npcs (5933), npc_spawns, npc_actions, npc_replies, npc_manual_poses",
     "ALT-004, ALT-007, ALT-009, ALT-045, DOF-021, DOF-023, DOF-080", ""),
    ("cartes-et-interactifs", W + "Managers/Maps," + W + "Records/Maps",
     "maps (7889), map_positions, map_scroll_actions, map_references, interactive_skills (19139), waypoints, known_zaaps, areas, subareas",
     "ALT-006, ALT-046, ALT-048",
     "Bords de map, teleportations, elements interactifs (soleils, portes, zaapi), poses des PNJ, corrections des banques, arenes, Sufokia."),
    ("echanges-boutiques-hdv", W + "Managers/Exchanges," + W + "Managers/Bidshops", "bidshops, bidshop_items, recipes",
     "ALT-023, DOF-028, DOF-064, DOF-081", ""),
    ("quetes", W + "Managers/Quests," + W + "Records/Quests",
     "quests (1937), quest_steps, quest_objectives (15477), quest_step_rewards",
     "ALT-011, ALT-012, DOF-034, DOF-036, DOF-037", ""),
    ("stats-et-formules", W + "Managers/Stats," + W + "Managers/Formulas," + W + "Managers/Experiences", "experiences, breeds",
     "DOF-009, DOF-052", ""),
    ("dialogues-pnj", W + "Managers/Dialogs", "npc_replies, npc_actions", "ALT-004, DOF-039", ""),
    ("raccourcis-et-presets", W + "Managers/Shortcuts," + W + "Managers/OneAir," + W + "Records/OneAir", "character_presets", "",
     "Les equipements rapides (presets) et la barre de raccourcis."),
    ("pont-web-et-audit", W + "Managers/Web," + W + "Web," + W + "Api",
     "actions (632), unhandled_log, staff_rights, oneair_settings, activity, admin_log",
     "ALT-025, ALT-037, ALT-047",
     "Le pont entre le panel web Go et le World : actions live, journal des non-geres, panneau staff, API d'audit /OneAirAudit/."),
    ("metiers-et-ateliers", W + "Managers/Jobs", "recipes (4566), skills", "",
     "Metiers, ateliers de ville et de forgemagie, Bestiologue, megalterations."),
    ("social-guildes-alliances", W + "Managers/Guilds," + W + "Managers/Alliances," + W + "Managers/Social," + W + "Managers/Parties," + W + "Records/Social",
     "guilds, guild_chest_items, oneair_guild_boosts, oneair_guild_donations, oneair_percos, alliances, friends_book", "", ""),
    ("commandes-de-chat", W + "Managers/Chat", "command_catalog (220)", "ALT-013, ALT-019",
     "Lister les commandes par role. 194 commandes dans le code ; command_catalog en base est le catalogue lu par le panel ; les scripts .csx de oneair/commands se rechargent avec .reloadcmds."),
    ("succes", W + "Managers/Achievements", "achievements (4062), achievement_objectives, achievement_rewards", "ALT-016", ""),
    ("classes-et-sorts-de-classe", W + "Managers/Breeds," + W + "Managers/Spells", "breeds (19), spells", "ALT-021, ALT-022", ""),
    ("beta", W + "Managers/Beta", "beta_whitelist (base giny_auth)", "",
     "Commandes et PNJ reserves aux beta-testeurs, changement de classe."),
    ("havre-sac", W + "Managers/HavenBag",
     "havenbag_state, havenbag_furnitures, havenbag_themes, havenbag_pen, havenbag_interactives, havenbag_deco_seen, oneair_pen_level",
     "ALT-001, DOF-053, DOF-058", ""),
    ("gestionnaires-reseau", W + "Handlers," + W + "Network", "", "ALT-003, ALT-008, DOF-013, DOF-015",
     "Comment un message client arrive a une methode [MessageHandler] ; role de OneAirMissingHandlers et OneAirNoopHandlers ; ou tombe un message sans gestionnaire (unhandled_log, categorie net_message)."),
    ("auth", "Servers/Giny.Auth", "accounts, beta_whitelist, world_characters, world_servers (base giny_auth)",
     "ALT-038, DOF-012, DOF-014", ""),
    ("protocole", "Giny.Protocol/Custom,Giny.Protocol/IPC", "", "ALT-003, ALT-008",
     "Giny.Protocol contient 1182 messages et 354 types generes ; ne decrire que Custom (enums maison) et IPC, et rappeler que Messages/Types sont generes."),
    ("lecture-des-donnees-client-d2o", "Giny.IO/D2O,Giny.IO/D2P,Giny.IO/DLM,Giny.IO/ELE", "", "",
     "Comment le serveur lit les fichiers du client (d2o, d2p, dlm, ele) ; D2OClasses contient 299 classes generees."),
    ("socle-core-et-orm", "Giny.Core,Giny.ORM", "", "",
     "Le socle : reseau, logs, pool, et l'ORM maison (attributs [Table], [Primary], [Update] ; un seul [Primary] par record ; toute propriete publique devient une colonne)."),
]


def main():
    log = open(ICI / "generation-fiches.log", "a", encoding="utf-8")

    def w(m):
        print(m, flush=True)
        log.write(m + "\n")
        log.flush()

    w(f"=== demarrage {time.strftime('%Y-%m-%d %H:%M')} - {len(MODULES)} modules ===")
    for nom, dossiers, tables, fiches, note in MODULES:
        if (SORTIE / f"{nom}.md").exists():
            w(f"[{nom}] deja fait, saute")
            continue
        t0 = time.time()
        args = [sys.executable, str(ICI / "fiche-module.py"), dossiers, nom, "--think", "low", "--max", "70000"]
        if tables:
            args += ["--tables", tables]
        if fiches:
            args += ["--fiches", fiches]
        if note:
            args += ["--note", note]
        r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")
        derniere = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ""
        erreur = (" ERREUR " + r.stderr.strip()[-300:]) if r.returncode else ""
        w(f"[{nom}] code {r.returncode} en {time.time() - t0:.0f} s | {derniere}{erreur}")
    w(f"=== TERMINE {time.strftime('%Y-%m-%d %H:%M')} ===")


if __name__ == "__main__":
    main()
