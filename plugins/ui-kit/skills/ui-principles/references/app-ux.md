# App and game UX on phones

From the juegayaprende admin tools (a voice quoting tool and a product
selector his parents use on Android and iPhone) and from pass-the-phone games.
Each item was a real complaint or request.

## Inputs
- Search, names and codes: `autocorrect="off" autocapitalize="off"
  spellcheck="false"` (`autocapitalize="words"` for person names is fine).
  *"These text searches should not have autocorrect."* The keyboard "fixing"
  a name or product code is worse than a typo.
- `enterkeyhint` matching the action ("done", "search", "next"); Enter submits.
- `inputmode` for numbers. Keep the field focused after adding, so the next
  entry is one tap away.

## Taps
- Controls tapped quickly (quantity steppers, "next player") get
  `touch-action: manipulation`. *"When I double tap, the page zooms in."* Do
  not use `user-scalable=no` or `maximum-scale=1`: that removes zoom for
  people who need it.
- Targets at least 44 px, with spacing; the destructive one is not next to
  the frequent one.
- No hover-only affordances. Hover effects are a bonus; on touch they do
  nothing. Prefer a visible pressed state.

## Lists
- **Newest on top.** *"If she has 30 products and adds one, she has to scroll
  to the bottom to see it."*
- **No duplicate rows.** Adding something already in the list increases it
  and moves it to the top.
- Remove controls nobody needs. A "change" button on every row was cut: *"I
  don't like it, let's remove it."* Fewer controls, bigger targets.
- Show only what is needed and link to the source of truth for the rest (the
  quote shows its number and total; editing and cancelling happen in the
  system that owns the data).

## Safety and memory
- Bulk destructive actions (select all / clear all / discard game) ask for
  confirmation in a modal.
- Dismissible help can come back: *"if you hide those instructions there
  should be a button to show them again; it shouldn't be a one-time action."*
  Persist the choice in localStorage and keep a visible "how does this work?"
  entry.
- Resuming state should be explicit (a "game in progress, continue?" banner
  is good) and discarding it confirms.
- When a context changes (category, round), reset the filters that belong to
  the old context. Ask the owner which ones should persist.

## Source of truth
- If data lives in another system, the UI must only pick from it. Voice or
  text search shows matches; nothing is added unless a real item is chosen.
  *"Always select a product from keyfacil, always."*

## Pass-the-phone and group play (games like impostor)
- Readable at arm's length and by someone who just got handed the phone: the
  key word or instruction is the biggest thing on screen, one per screen.
- Secret information is hidden until a deliberate tap and hidden again before
  passing ("tap to see" / "hide and pass").
- One primary action per screen, at the bottom where the thumb is, full
  width. Secondary actions are visibly secondary.
- Every phase says whose turn it is and what to do in one short line.
- Works offline, no sign-up, and starts in as few taps as possible: the
  audience "just wants to play for a while".
- Motion only when it carries meaning (a reveal, a result), and none when the
  system asks for reduced motion.

## Installable web apps
- If the owner wants it on the home screen, write the steps for both iOS
  Safari (Share → Add to Home Screen) and Android Chrome, test them on real
  devices, and keep them re-openable from the UI.
- Give it the name people use and a proper icon.
