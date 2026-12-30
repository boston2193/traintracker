# Alert cards

`cards.json` (one folder up) adds cards to the app with no app update. This folder holds the pictures.

## Add a new type of card

Put it in `kinds`. After that the app spots it in alerts by itself.

```json
{
  "id": "turkey",
  "title": "He lives here",
  "what": "Turkey on the tracks",
  "tier": "legendary",
  "often": "first ever",
  "match": "\\bturkeys?\\b",
  "train": true
}
```

- `id`: letters and numbers only. Don't change it later.
- `tier`: `rare`, `epic` or `legendary`. For an uncommon card, use `"tier": "rare", "newTier": "uncommon"`: version 1.7 shows Rare, later versions show Uncommon.
- `match`: leave it out for a card the app shouldn't hand out by itself. Otherwise, the words to look for in the alert. `raccoon|opossum` means either one.
- `train`: `true` if the picture has a train in it. Then it needs four pictures: `card-turkey-red.png`, `-orange`, `-blue` and `-green`. If `false`, one picture: `card-turkey.png`.

Pictures are 894 x 594 PNGs with a clear background.

## Add an alert the app missed

Put it in `cards`. People who follow that line get it the next time they open the app.

```json
{
  "id": "duck-2027-01-04",
  "kind": "duck",
  "line": "green",
  "date": "2027-01-04T17:20:00-05:00",
  "text": "Green Line E Branch: Delays of about 10 minutes due to ducks on the tracks at Magoun Square.",
  "place": "Magoun Square"
}
```

- `kind`: one from `kinds`, or one built into the app: car, tree, object, treewire, trespass, flood, rail, truckderail, truck, bike, duck, animal, trash, cart, balloon, uphill, overshot, sinkhole, ice, unclean, speedo, snow, parade, streak.
- `line`: red, orange, blue, green or mattapan.
- Add `"everyone": true` to give it to everybody.

## Take one back

Put its `id` (or a whole kind) in `hide`. Cards people already added stay with them.

Never make cards for alerts where someone was hurt. For a trespasser, wait until it's clear nobody was.
