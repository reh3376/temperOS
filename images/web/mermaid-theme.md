# Mermaid theme for the design package's diagrams

Paste this first line into a Mermaid diagram to use the brand colours (light mode, direction C). Existing diagrams are not restyled unless the owner asks. Colours come from `images/brand/palette.json`.

```
%%{init: {'theme': 'base', 'themeVariables': {'background': '#e3e7ea', 'primaryColor': '#d3d9de', 'primaryTextColor': '#1f2830', 'primaryBorderColor': '#2d3842', 'lineColor': '#2d3842', 'secondaryColor': '#b9c4cb', 'tertiaryColor': '#e3e7ea', 'noteBkgColor': '#f4f5f6', 'noteTextColor': '#1f2830', 'fontFamily': 'Inter, sans-serif'}}}%%
```

Dark mode (direction A):

```
%%{init: {'theme': 'base', 'themeVariables': {'background': '#20262c', 'primaryColor': '#29313a', 'primaryTextColor': '#e4e8ec', 'primaryBorderColor': '#8c97a2', 'lineColor': '#d3d9e0', 'secondaryColor': '#39424b', 'tertiaryColor': '#20262c', 'noteBkgColor': '#29313a', 'noteTextColor': '#e4e8ec', 'fontFamily': 'Inter, sans-serif'}}}%%
```

Use the accent colours (`#a8895f` light, `#e2c58c` dark) for one highlighted node per diagram at most.
