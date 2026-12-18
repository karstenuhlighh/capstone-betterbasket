# Arbeitsregeln für Claude

## Neue Dateien

- Niemals direkt komplett neue Dateien (Skripte, Notebooks, Module) erstellen und im selben Zug ausführen.
- Vorher zeigen, was die Datei tun soll (Zweck, Inhalt oder Code), und auf die Freigabe des Nutzers warten.
- Erst nach der Freigabe die Datei anlegen. Ausführen nur, wenn der Nutzer es ebenfalls freigegeben hat.
- Bestehende Dateien ändern ist davon nicht betroffen, der Nutzer sieht dort den Diff.

## Commits und Push

- Committen und pushen nur, wenn der Nutzer es ausdrücklich verlangt.
- Autor jedes Commits ist immer der Nutzer, der die Session führt: die lokal eingestellte Git-Identität (`git config user.name` / `user.email`). Autor nie ändern, kein `--author`, keine andere Identität.
- Keine Zeile `Co-Authored-By: Claude …` und keine andere Claude-Nennung in Commit-Nachrichten oder Pull Requests, damit auf GitHub nur der Nutzer als Contributor erscheint.
