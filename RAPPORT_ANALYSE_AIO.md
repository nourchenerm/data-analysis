# Analyse AiO — essai eau / force

## Conclusion à ce stade

Le fichier fournit une **preuve exploratoire** que `C1_raw` évolue au cours de
l'essai, et que son niveau de repos après relâchement de la force augmente avec
le volume d'eau supposé. Il ne permet pas encore de valider un modèle de
présence d'eau : il n'y a qu'un seul essai progressif, pas de répétitions à
volume constant ni de conditions sèches de contrôle.

## Données réellement disponibles

| Élément | Observation | Conséquence |
|---|---:|---|
| Échantillons | 30 744 | durée `T` ≈ 3 074 s, pas nominal 0,1 s |
| Capteur exploitable | `C1_raw` | `C2_raw`, `C3_raw`, `C4_raw` sont tous nuls |
| Probabilités eau | `WET1_prob`, `WET2_prob`, `WET3_prob` = 0 partout | elles ne constituent pas une vérité terrain ni une sortie modèle utilisable |
| Séquence supposée | 30 ajouts de 5 ml, de 5 à 150 ml | les deux derniers segments sont du repos final, pas 155/160 ml |
| Séquence initiale | force appliquée sur capteur sec | référence expérimentale à conserver ; non incluse dans la régression faute de répétitions sèches |
| Horodatage | nom « 01052026 » ; `datetime` = 19 mars 2026 UTC | métadonnée à clarifier |

## Résultats qui restent défendables

### Réponse globale sous sollicitation

Sur les 30 cycles interprétés comme 5 à 150 ml, le maximum de `C1_raw` sous
sollicitation est corrélé au volume cumulé (`r = 0,823`). L'amplitude calculée
entre le niveau initial du cycle et ce maximum est aussi corrélée (`r = 0,804`).

Ces deux chiffres montrent une tendance dans **cet enchaînement unique**. Ils
ne démontrent pas que l'eau est la seule cause : le volume augmente en même
temps que le temps, l'historique mécanique et la dérive éventuelle du capteur.

### Répétabilité

La réponse globale de cycle a un CV d'amplitude de 7,42 %. Ce n'est toutefois
pas une mesure de répétabilité à niveau d'eau constant : chaque cycle possède
un volume différent. Les temps de montée et les pentes sont beaucoup plus
variables (CV ≈ 21 % et 33 %), et la pente pendant maintien est très instable
(CV ≈ 86 %).

Conclusion : la répétabilité proprement dite est **non démontrée** avec ce
fichier. Elle nécessite au moins 3 à 5 répétitions indépendantes par volume.

### Réponse immédiate au versement

Le notebook détecte un pic net avant la force dans 22 des 32 segments analysés
(68,8 %). Cela indique que la forme transitoire du versement n'est pas stable.
Les deux segments de repos final ont été inclus par erreur dans ces 32 segments
et doivent être exclus : la proportion correcte doit être recalculée sur les
30 cycles eau seulement.

## Incompatibilités / erreurs à corriger dans le notebook

1. **Erreur d'index de début de force (critique).** Dans les sorties de la
   cellule 42, plusieurs `debut_force_idx` sont postérieurs à
   `pic_force_idx`. Cela produit des durées de montée négatives et des
   amplitudes proches de zéro. Les résultats de la cellule 43 sur
   `amplitude_force`, `duree_montee_force_s` et leur CV ne sont donc pas
   interprétables.
2. **Repos final traité comme eau.** `N_CYCLES_EAU = 33` / la segmentation
   conduit à attribuer 155 et 160 ml à des zones nommées « Repos final ».
   Les analyses eau/force doivent être limitées aux 30 cycles étiquetés
   `C1 — 5 ml` à `C30 — 150 ml`.
3. **Régression volume-confondue.** Le volume croît strictement avec le temps.
   Une corrélation volume-signal peut refléter l'eau, mais aussi la dérive,
   l'hystérésis ou l'accumulation mécanique. Il faut des essais randomisés et
   des retours au sec pour séparer ces effets.
4. **Définition de la force insuffisamment ancrée.** La force est déduite de la
   forme du même signal que celui servant à mesurer l'eau. Sans marqueur
   externe de l'instant et de la valeur de force, la séparation versement /
   force est fragile.
5. **`datetime` vs `T`.** `T` avance régulièrement de 0,1 s alors que
   `datetime` a des intervalles de 7 à 1 446 ms. Utiliser `T` pour les durées
   internes, et conserver `datetime` uniquement comme horodatage d'origine.

## Organisation recommandée du notebook

1. **Configuration et protocole** : capteur, masse/force, volumes, ordre,
   nombre de répétitions, température et critère de séchage.
2. **Chargement et contrôle qualité** : séparateur `;`, décimale `,`, colonnes
   actives, valeurs manquantes, cohérence de `T`.
3. **Vérité terrain / annotations** : table explicite avec une ligne par cycle
   (`cycle`, `volume_ml`, `start_water`, `end_water`, `start_force`,
   `end_force`). Ne pas inférer les deux derniers segments comme de l'eau.
4. **Features sans force** : niveau avant versement, variation après un délai
   fixe, pente, aire sous la courbe, bruit sur une fenêtre stable.
5. **Features sous force** : delta entre la fenêtre pré-force et une fenêtre
   fixe pendant force ; delta post-relâchement à 1 s / 5 s / 20 s. Toute borne
   doit respecter `start_force <= peak_force <= end_force`.
6. **Statistiques** : graphiques par répétition, moyenne ± IC 95 %, CV à
   volume fixe, régression avec intervalles et validation par essai séparé.
7. **Modèle** : commencer par une classification sec/humide à l'aide de
   features pré-force. Ne viser une régression de volume qu'après validation
   de la répétabilité et de l'indépendance essai/volume.

## Protocole minimal pour la phase 2

- Niveaux : 0, 5, 10, 25, 50, 100, 150 ml (à adapter à l'usage réel).
- Au moins 5 répétitions indépendantes par niveau, dans un ordre aléatoire.
- Inclure une remise à l'état sec vérifiée entre essais et enregistrer la
  température / le temps depuis le versement.
- Appliquer une force contrôlée, mesurée et synchronisée (niveau et durée).
- Séparer apprentissage et validation par **essai complet**, jamais par lignes
  d'un même essai.

Critère de décision : valider d'abord la détection sec/humide (sensibilité,
spécificité, faux positifs à sec). Ensuite seulement, tester l'estimation de
volume avec MAE et intervalles de prédiction.
