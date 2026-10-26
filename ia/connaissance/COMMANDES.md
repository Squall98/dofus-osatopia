# Commandes de chat — généré le 5 septembre 2026 (code `[ChatCommand]` + table `command_catalog`)

Usage en jeu : `.nom arguments`. Rôle 5 = administrateur, 3 = GM padawan, 2 = modérateur, 1 = joueur (bêta-testeurs inclus).
Les commandes « script » vivent dans `oneair/commands/*.csx` et se rechargent avec `.reloadcmds` sans recompiler.

| Commande | Rôle | Signature (catalogue) | Où |
|---|---|---|---|
| `.addnpc` | Administrateur | Int16 templateId | `Managers/Chat/ChatCommands.cs` |
| `.addnpcshop` | Administrateur | Int16 templateId, Int32 itemType | `Managers/Chat/ChatCommands.cs` |
| `.addzaap` | Administrateur | Int32 elementId, Int32 zoneId | `Managers/Chat/ChatCommands.cs` |
| `.addzaapi` | Administrateur | Int32 elementId | `Managers/Chat/ChatCommands.cs` |
| `.alliancecreate` | Administrateur |  | `Managers/Chat/OneAirChatCommands.cs` |
| `.altcat` | Administrateur | Int32 categoryId | `Managers/Alterations/OneAirAlterationCommands.cs` |
| `.alterationclear` | Administrateur |  | `Managers/Alteres/OneAirAltereCommands.cs` |
| `.alterationremove` | Administrateur | Int32 alterationId | `Managers/Alteres/OneAirAltereCommands.cs` |
| `.alterations` | Administrateur |  | `Managers/Alterations/OneAirAlterationCommands.cs` |
| `.alteredex` | Administrateur |  | `Managers/Alteres/OneAirAltereCommands.cs` |
| `.altereevent` | Administrateur | Int64 templateId, Int32 minutes | `Managers/Alteres/OneAirAltereEvents.cs` |
| `.altereevents` | Administrateur |  | `Managers/Alteres/OneAirAltereEvents.cs` |
| `.altereeventstop` | Administrateur |  | `Managers/Alteres/OneAirAltereEvents.cs` |
| `.alteregive` | Administrateur | Int64 templateId | `Managers/Alteres/OneAirAltereCommands.cs` |
| `.alteregivekroma` | Administrateur | Int64 templateId | `Managers/Alteres/OneAirAltereCommands.cs` |
| `.altereid` | Administrateur | texte libre | `Managers/Chat/OneAirChatCommands.cs` |
| `.altereivs` | Administrateur | Int64 templateId, Int32 force, Int32 intelligence, Int32 chance, Int32 agilite, Int32 vitalite, Int32 puissance | `Managers/Alteres/OneAirAltereCommands.cs` |
| `.altereivsfix` | Administrateur |  | `Managers/Alteres/OneAirAltereCommands.cs` |
| `.alterespawn` | Administrateur |  | `Managers/Alteres/OneAirAltereCommands.cs` |
| `.alterezone` | Administrateur |  | `Managers/Alteres/OneAirAltereCommands.cs` |
| `.altgrant` | Administrateur | Int32 alterationId | `Managers/Alterations/OneAirAlterationCommands.cs` |
| `.altgrantfights` | Administrateur | Int32 alterationId, Int32 fights | `Managers/Alterations/OneAirAlterationCommands.cs` |
| `.altrevoke` | Administrateur | Int32 alterationId | `Managers/Alterations/OneAirAlterationCommands.cs` |
| `.amener` | Administrateur | String targetName | `Managers/Chat/ChatCommands.cs` |
| `.atelier` | Administrateur | Int32 skillId | `Managers/Jobs/OneAirBestiologueCommands.cs` |
| `.betabugdone` | Administrateur | Int64 id | `Managers/Beta/OneAirBetaCommands.cs` |
| `.betabugs` | Administrateur |  | `Managers/Beta/OneAirBetaCommands.cs` |
| `.betastatus` | Administrateur |  | `Managers/Beta/OneAirBetaCommands.cs` |
| `.betawhitelist` | Administrateur | String action | `Managers/Beta/OneAirBetaCommands.cs` |
| `.breedrush` | Administrateur |  | `Managers/Alteres/OneAirAltereCommands.cs` |
| `.buffs` | Administrateur |  | `Managers/Chat/ChatCommands.cs` |
| `.capturerate` | Administrateur | Int64 templateId | `Managers/Alteres/OneAirAltereCommands.cs` |
| `.capturerateset` | Administrateur | Int64 templateId, Int32 value | `Managers/Alteres/OneAirAltereCommands.cs` |
| `.cell` | Administrateur |  | `Managers/Chat/OneAirChatCommands.cs` |
| `.compagnonreset` | Administrateur |  | `Managers/Alteres/OneAirCompanion.cs` |
| `.compagnonxp` | Administrateur | Int32 amount | `Managers/Alteres/OneAirCompanion.cs` |
| `.copymonsterspell` | Administrateur | Int16 monsterId | `Managers/Chat/ChatCommands.cs` |
| `.craft` | Administrateur | Int32 elementId, Int32 skillType | `Managers/Chat/ChatCommands.cs` |
| `.croquette` | Administrateur | Byte tier | `Managers/Alteres/OneAirAltereCommands.cs` |
| `.djgo` | Administrateur | Int64 dungeonId | `Managers/Chat/OneAirChatCommands.cs` |
| `.doom` | Administrateur |  | `Managers/Chat/ChatCommands.cs` |
| `.doors` | Administrateur |  | `Managers/Chat/OneAirChatCommands.cs` |
| `.elements` | Administrateur |  | `Managers/Chat/ChatCommands.cs` |
| `.elems` | Administrateur |  | `Managers/Chat/OneAirChatCommands.cs` |
| `.event` | Administrateur |  | `Managers/Chat/ChatCommands.cs` |
| `.fight` | Administrateur |  | `Managers/Chat/ChatCommands.cs` |
| `.fights` | Administrateur |  | `Managers/Chat/ChatCommands.cs` |
| `.frisereset` | Administrateur |  | `Managers/Alteres/OneAirAltereCommands.cs` |
| `.frisestate` | Administrateur |  | `Managers/Alteres/OneAirAltereCommands.cs` |
| `.gocell` | Administrateur | Int16 cellId | `Managers/Chat/OneAirChatCommands.cs` |
| `.gotomap` | Administrateur | Int64 mapId | `Managers/Chat/ChatCommands.cs` |
| `.guild` | Administrateur |  | `Managers/Chat/ChatCommands.cs` |
| `.guildcreate` | Administrateur |  | `Managers/Chat/OneAirChatCommands.cs` |
| `.hbfurn` | Administrateur | Int32 furnitureTypeId | `Managers/HavenBag/OneAirHavenBagPatch.cs` |
| `.hbset` | Administrateur | String type, Int32 elemId | `Managers/Chat/OneAirChatCommands.cs` |
| `.infos` | Administrateur |  | `Managers/Chat/ChatCommands.cs` |
| `.invlist` | Administrateur |  | `Managers/Chat/OneAirChatCommands.cs` |
| `.iteffadd` | Administrateur | Int32 uid, Int16 effectId, Int32 value | `Managers/Chat/OneAirChatCommands.cs` |
| `.iteffdel` | Administrateur | Int32 uid, Int32 index | `Managers/Chat/OneAirChatCommands.cs` |
| `.iteffset` | Administrateur | Int32 uid, Int32 index, Int32 value | `Managers/Chat/OneAirChatCommands.cs` |
| `.itemdump` | Administrateur |  | `Managers/Chat/OneAirChatCommands.cs` |
| `.itemid` | Administrateur | texte libre | `Managers/Chat/OneAirChatCommands.cs` |
| `.iteminfo` | Administrateur | Int32 uid | `Managers/Chat/OneAirChatCommands.cs` |
| `.itemlist` | Administrateur | Int16 id | `Managers/Chat/ChatCommands.cs` |
| `.items` | Administrateur |  | `Managers/Chat/ChatCommands.cs` |
| `.itemset` | Administrateur | Int32 id | `Managers/Chat/ChatCommands.cs` |
| `.jobxp` | Administrateur | Int64 amount | `Managers/Chat/ChatCommands.cs` |
| `.kromachanceset` | Administrateur | Int64 templateId, Int32 perMille | `Managers/Alteres/OneAirAltereCommands.cs` |
| `.look` | Administrateur | String lookStr | `Managers/Chat/ChatCommands.cs` |
| `.map` | Administrateur |  | `Managers/Chat/ChatCommands.cs` |
| `.mobedexrewardreset` | Administrateur |  | `Managers/Alteres/OneAirAltereCommands.cs` |
| `.monsters` | Administrateur | String monsters | `Managers/Chat/ChatCommands.cs` |
| `.mvnpc` | Administrateur | Int64 spawnId | `Managers/Chat/ChatCommands.cs` |
| `.mvnpccell` | Administrateur | Int64 spawnId, Int16 cellId | `Managers/Chat/ChatCommands.cs` |
| `.nocollide` | Administrateur |  | `Managers/Chat/ChatCommands.cs` |
| `.notif` | Administrateur | String message | `Managers/Chat/ChatCommands.cs` |
| `.npclist` | Administrateur |  | `Managers/Chat/OneAirChatCommands.cs` |
| `.npcs` | Administrateur |  | `Managers/Chat/ChatCommands.cs` |
| `.nuke` | Administrateur |  | `Managers/Chat/OneAirChatCommands.cs` |
| `.party` | Administrateur |  | `Managers/Chat/ChatCommands.cs` |
| `.percolist` | Administrateur |  | `Managers/Alliances/OneAirTaxCollectors.cs` |
| `.percoremove` | Administrateur |  | `Managers/Alliances/OneAirTaxCollectors.cs` |
| `.quest` | Administrateur | Int16 id | `Managers/Chat/ChatCommands.cs` |
| `.questreset` | Administrateur | Int16 questId | `Managers/Chat/OneAirChatCommands.cs` |
| `.queststate` | Administrateur | Int16 questId | `Managers/Chat/OneAirChatCommands.cs` |
| `.rdmap` | Administrateur | Int16 subareaId | `Managers/Chat/ChatCommands.cs` |
| `.relative` | Administrateur |  | `Managers/Chat/ChatCommands.cs` |
| `.reliquegive` | Administrateur | Int32 relicId | `Managers/Alteres/OneAirRelics.cs` |
| `.reliqueres` | Administrateur | Int32 relicId, Int32 amount | `Managers/Alteres/OneAirRelics.cs` |
| `.removespells` | Administrateur |  | `Managers/Chat/ChatCommands.cs` |
| `.repop` | Administrateur |  | `Managers/Chat/ChatCommands.cs` |
| `.restore` | Administrateur | String targetName | `Managers/Chat/ChatCommands.cs` |
| `.rmin` | Administrateur | Int32 elementId | `Managers/Chat/ChatCommands.cs` |
| `.rmnpc` | Administrateur | Int64 spawnId | `Managers/Chat/ChatCommands.cs` |
| `.shop` | Administrateur |  | `Managers/Chat/ChatCommands.cs` |
| `.smith` | Administrateur | Int32 elementId, Int32 skillType | `Managers/Chat/ChatCommands.cs` |
| `.songesfloor` | Administrateur | Int32 floor | `Managers/Alteres/OneAirSonges.cs` |
| `.sun` | Administrateur | Int32 elementId, Int32 mapId, Int16 cellId | `Managers/Chat/ChatCommands.cs` |
| `.test` | Administrateur |  | `Managers/Chat/ChatCommands.cs` |
| `.tp` | Administrateur | Int16 x, Int16 y | `Managers/Chat/ChatCommands.cs` |
| `.tpcell` | Administrateur | Int16 cellId | `Managers/Chat/ChatCommands.cs` |
| `.tpmode` | Administrateur |  | `Managers/Chat/ChatCommands.cs` |
| `.trousseau` | Administrateur |  | `Managers/Chat/ChatCommands.cs` |
| `.unlook` | Administrateur |  | `Managers/Chat/ChatCommands.cs` |
| `.unpinnpc` | Administrateur | Int64 spawnId | `Managers/Chat/ChatCommands.cs` |
| `.viderinv` | Administrateur | viderinv.csx | script `commands/viderinv.csx` |
| `.exp` | GM padawan | Int64 amount | `Managers/Chat/ChatCommands.cs` |
| `.go` | GM padawan | Int32 mapId | `Managers/Chat/ChatCommands.cs` |
| `.goto` | GM padawan | String targetName | `Managers/Chat/ChatCommands.cs` |
| `.item` | GM padawan | Int16 itemId, Int32 quantity | `Managers/Chat/ChatCommands.cs` |
| `.kamas` | GM padawan | Int64 amount | `Managers/Chat/ChatCommands.cs` |
| `.level` | GM padawan | Int16 newLevel | `Managers/Chat/ChatCommands.cs` |
| `.ornament` | GM padawan | Int16 id | `Managers/Chat/ChatCommands.cs` |
| `.spell` | GM padawan | Int16 spellId | `Managers/Chat/ChatCommands.cs` |
| `.title` | GM padawan | Int16 id | `Managers/Chat/ChatCommands.cs` |
| `.oneairstaff` | Modérateur | texte libre | `Managers/Web/OneAirStaffPanel.cs` |
| `.spellAnim` | Modérateur | Int16 spellId | `Managers/Chat/ChatCommands.cs` |
| `.alteres` | Joueur |  | `Managers/Alteres/OneAirAltereCommands.cs` |
| `.altspawn` | Joueur | panneau.csx | script `commands/altspawn.csx` |
| `.altspectre` | Joueur | panneau.csx | script `commands/altspectre.csx` |
| `.bestiologue` | Joueur |  | `Managers/Jobs/OneAirBestiologueCommands.cs` |
| `.bestiomat` | Joueur |  | `Managers/Jobs/OneAirBestiologueCommands.cs` |
| `.beta` | Joueur |  | `Managers/Beta/OneAirBetaNpc.cs` |
| `.betaalteall` | Joueur | betaalteall.csx | script `commands/betaalteall.csx` |
| `.betaaltere` | Joueur | Int64 templateId | `Managers/Beta/OneAirBetaNpc.cs` |
| `.betaalteres` | Joueur |  | `Managers/Beta/OneAirBetaNpc.cs` |
| `.betabug` | Joueur | texte libre | `Managers/Beta/OneAirBetaCommands.cs` |
| `.betaclasse` | Joueur | texte libre | `Managers/Beta/OneAirClassChange.cs` |
| `.betaelements` | Joueur | betaelements.csx | script `commands/betaelements.csx` |
| `.betaheal` | Joueur | betaheal.csx | script `commands/betaheal.csx` |
| `.betakamas` | Joueur | Int64 amount | `Managers/Beta/OneAirBetaNpc.cs` |
| `.betakillmobs` | Joueur | betamobs.csx | script `commands/betakillmobs.csx` |
| `.betakroma` | Joueur | Int64 templateId | `Managers/Beta/OneAirBetaNpc.cs` |
| `.betametier` | Joueur | betametier.csx | script `commands/betametier.csx` |
| `.betamob` | Joueur | betamobs.csx | script `commands/betamob.csx` |
| `.betaniveau` | Joueur | Int16 level | `Managers/Beta/OneAirBetaNpc.cs` |
| `.betanuke` | Joueur |  | `Managers/Beta/OneAirBetaNpc.cs` |
| `.betaosatons` | Joueur | Int32 amount | `Managers/Beta/OneAirBetaNpc.cs` |
| `.betapack` | Joueur |  | `Managers/Beta/OneAirBetaNpc.cs` |
| `.betapnj` | Joueur | betapnj.csx | script `commands/betapnj.csx` |
| `.betaready` | Joueur |  | `Managers/Beta/OneAirBetaNpc.cs` |
| `.betarepop` | Joueur | betamobs.csx | script `commands/betarepop.csx` |
| `.betaspawnaltere` | Joueur | betamobs.csx | script `commands/betaspawnaltere.csx` |
| `.betastat` | Joueur | betastat.csx | script `commands/betastat.csx` |
| `.betatempotons` | Joueur | Int32 amount | `Managers/Beta/OneAirBetaNpc.cs` |
| `.betatuer` | Joueur | betatuer.csx | script `commands/betatuer.csx` |
| `.boost` | Joueur | String boostId | `Managers/Chat/ChatCommands.cs` |
| `.breed` | Joueur | Int64 templateId | `Managers/Alteres/OneAirAltereCommands.cs` |
| `.breedcollect` | Joueur |  | `Managers/Alteres/OneAirAltereCommands.cs` |
| `.breedstate` | Joueur |  | `Managers/Alteres/OneAirAltereCommands.cs` |
| `.classe` | Joueur | panneau.csx | script `commands/classe.csx` |
| `.coffre` | Joueur |  | `Managers/Chat/ChatCommands.cs` |
| `.combatfin` | Joueur | panneau.csx | script `commands/combatfin.csx` |
| `.combatsoin` | Joueur | panneau.csx | script `commands/combatsoin.csx` |
| `.compagnonchoose` | Joueur | Int32 starterId | `Managers/Alteres/OneAirCompanion.cs` |
| `.compagnonpick` | Joueur | Int32 index | `Managers/Alteres/OneAirCompanion.cs` |
| `.compagnonreroll` | Joueur |  | `Managers/Alteres/OneAirCompanion.cs` |
| `.compagnonstate` | Joueur |  | `Managers/Alteres/OneAirCompanion.cs` |
| `.dj` | Joueur |  | `Managers/Chat/OneAirChatCommands.cs` |
| `.don` | Joueur | Int64 montant | `Managers/Chat/ChatCommands.cs` |
| `.fiche` | Joueur | panneau.csx | script `commands/fiche.csx` |
| `.hbclear` | Joueur |  | `Managers/HavenBag/OneAirHavenBagPatch.cs` |
| `.hbdeco` | Joueur |  | `Managers/HavenBag/OneAirHavenBagPatch.cs` |
| `.help` | Joueur |  | `Managers/Chat/ChatCommands.cs` |
| `.jet` | Joueur | panneau.csx | script `commands/jet.csx` |
| `.jetinfo` | Joueur | panneau.csx | script `commands/jetinfo.csx` |
| `.jetset` | Joueur | panneau.csx | script `commands/jetset.csx` |
| `.mega` | Joueur |  | `Managers/Jobs/OneAirMegalterationRecipes.cs` |
| `.megaltere` | Joueur |  | `Managers/Jobs/OneAirBestiologueCommands.cs` |
| `.oneairascup` | Joueur | Int32 itemId | `Managers/Alteres/OneAirDofusAscension.cs` |
| `.oneairawaken` | Joueur | Int64 altereId | `Managers/Alteres/OneAirAltereAwakening.cs` |
| `.oneairbreed` | Joueur | Int32 uidA, Int32 uidB | `Managers/Alteres/OneAirUiChannel.cs` |
| `.oneaircerts` | Joueur |  | `Managers/Alteres/OneAirUiChannel.cs` |
| `.oneaircollect` | Joueur |  | `Managers/Alteres/OneAirUiChannel.cs` |
| `.oneairdex` | Joueur |  | `Managers/Alteres/OneAirUiChannel.cs` |
| `.oneairdexsel` | Joueur | Int32 monsterId | `Managers/Alteres/OneAirUiChannel.cs` |
| `.oneairdofus` | Joueur |  | `Managers/Alteres/OneAirAlteriaDofus.cs` |
| `.oneairdofusbuy` | Joueur | Int32 itemId | `Managers/Alteres/OneAirAlteriaDofus.cs` |
| `.oneairgoto` | Joueur | Int64 mapId | `Managers/Alteres/OneAirAlteriaTravel.cs` |
| `.oneairhbbuy` | Joueur | Int32 themeId | `Managers/HavenBag/OneAirHavenBagShop.cs` |
| `.oneairhbshop` | Joueur |  | `Managers/HavenBag/OneAirHavenBagShop.cs` |
| `.oneairhbuse` | Joueur | Int32 themeId | `Managers/HavenBag/OneAirHavenBagShop.cs` |
| `.oneairpen` | Joueur |  | `Managers/HavenBag/OneAirHavenBagPen.cs` |
| `.oneairpenclear` | Joueur | Int32 slot | `Managers/HavenBag/OneAirHavenBagPen.cs` |
| `.oneairpencollect` | Joueur |  | `Managers/HavenBag/OneAirHavenBagPen.cs` |
| `.oneairpenset` | Joueur | Int32 slot, Int64 altereId | `Managers/HavenBag/OneAirHavenBagPen.cs` |
| `.oneairpenup` | Joueur |  | `Managers/HavenBag/OneAirHavenBagPen.cs` |
| `.oneairreroll` | Joueur | Int64 altereId, Int32 statIndex | `Managers/Alteres/OneAirUiChannel.cs` |
| `.oneairseason` | Joueur |  | `Managers/Alteres/OneAirSeason.cs` |
| `.oneairseasonclaim` | Joueur |  | `Managers/Alteres/OneAirSeason.cs` |
| `.oneairspin` | Joueur |  | `Managers/Alteres/OneAirUiChannel.cs` |
| `.oneairstate` | Joueur |  | `Managers/Alteres/OneAirUiChannel.cs` |
| `.oneairtravel` | Joueur |  | `Managers/Alteres/OneAirAlteriaTravel.cs` |
| `.online_data` | Joueur |  | `Managers/Chat/OneAirChatCommands.cs` |
| `.percoattack` | Joueur |  | `Managers/Alliances/OneAirTaxCollectors.cs` |
| `.percocollect` | Joueur |  | `Managers/Alliances/OneAirTaxCollectors.cs` |
| `.percohire` | Joueur |  | `Managers/Alliances/OneAirTaxCollectors.cs` |
| `.percoinfo` | Joueur |  | `Managers/Alliances/OneAirTaxCollectors.cs` |
| `.percolaunch` | Joueur |  | `Managers/Alliances/OneAirTaxCollectors.cs` |
| `.percoleave` | Joueur |  | `Managers/Alliances/OneAirTaxCollectors.cs` |
| `.percopick` | Joueur | Int64 altereId | `Managers/Alliances/OneAirTaxCollectors.cs` |
| `.plan` | Joueur | carte.csx | script `commands/plan.csx` |
| `.poutch` | Joueur | poutch.csx | script `commands/poutch.csx` |
| `.rejoindre` | Joueur | panneau.csx | script `commands/rejoindre.csx` |
| `.reliquebadge` | Joueur | Int32 badgeId | `Managers/Alteres/OneAirRelicBonds.cs` |
| `.reliqueequip` | Joueur | Int32 relicId, Int64 altereId | `Managers/Alteres/OneAirRelicBonds.cs` |
| `.reliquestate` | Joueur |  | `Managers/Alteres/OneAirRelics.cs` |
| `.reliqueup` | Joueur | Int32 relicId | `Managers/Alteres/OneAirRelics.cs` |
| `.reloadcmds` | Joueur |  | `Managers/Scripting/OneAirCommandScripts.cs` |
| `.setkamas` | Joueur | panneau.csx | script `commands/setkamas.csx` |
| `.songes` | Joueur |  | `Managers/Alteres/OneAirSonges.cs` |
| `.songesgo` | Joueur |  | `Managers/Alteres/OneAirSonges.cs` |
| `.songesopen` | Joueur | Int32 tier | `Managers/Alteres/OneAirSonges.cs` |
| `.songesperk` | Joueur | Int32 perkId | `Managers/Alteres/OneAirSonges.cs` |
| `.songesstop` | Joueur |  | `Managers/Alteres/OneAirSonges.cs` |
| `.spawn` | Joueur |  | `Managers/Chat/ChatCommands.cs` |
| `.start` | Joueur |  | `Managers/Chat/ChatCommands.cs` |
| `.tpmap` | Joueur | carte.csx | script `commands/tpmap.csx` |
| `.tresorerie` | Joueur |  | `Managers/Chat/ChatCommands.cs` |
| `.who` | Joueur |  | `Managers/Chat/OneAirChatCommands.cs` |

220 commandes (194 dans le code C#, 220 dans le catalogue, 26 scripts .csx).
