<p align="center"><img src="imagens/capa.gif" alt="AbelhaSkill: a 3D honeycomb where each cell uses one of the skill's 36 palettes" width="100%"></p>

# AbelhaSkill

[Português](README.md)

A coding and design skill for Claude and other coding agents. It builds systems, websites, apps and 3D games with their own look, sticks to what you asked for, and checks the result on screen before calling it done.

The skill's instructions are written in Brazilian Portuguese. Agents can follow them and still answer in your language.

## Install

```bash
npx skills add abelhaoficial/abelhaskill
```

Or as a Claude Code plugin:

```
/plugin marketplace add abelhaoficial/abelhaskill
/plugin install abelhaskill@abelhaskill
```

Using an AI that can't install skills? Paste [this short text](skills/abelhaskill/references/outras-ias.md#texto-para-colar) before your request.

## What it does

1. **Writes down everything you asked for** and only ticks an item once it has seen it working.
2. **Shows three different designs** and avoids ones it used recently. [Try it with your business](https://abelhaoficial.github.io/abelhaskill/#experimentar) (in Portuguese).
3. **Finds the cause before fixing**, names the file and line, and proves the fix. Large jobs can be split across background agents, one owner per file.
4. **Builds without touching the rest**, then flags any file that changed outside the request.
5. **Opens the screens, finds errors and fixes them**, at phone and desktop sizes, with screenshots.
6. **Offers a security check** of your own system at the end.

<img src="imagens/opcoes.png" alt="Three different designs for the same pizzeria" width="100%">

It also knows 50 business types, measures reference websites you point it to, reports colors and fonts that drift from the chosen design, runs as an MCP server, and answers design questions from a searchable library (UX rules, charts, 1,934 Google Fonts, 23 stacks). That library uses data from [UI UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill), MIT, © 2024 Next Level Builder.

Optional: a local code map with [Graphify](https://github.com/Graphify-Labs/graphify) and one note per project in your Obsidian vault.

## Support

Questions or problems? [WhatsApp +55 85 98414-6479](https://wa.me/5585984146479) or [open an issue](https://github.com/abelhaoficial/abelhaskill/issues).

Free under the [MIT license](LICENSE). In Brazil you can [donate any amount with Pix](README.md#apoie-com-pix). A star helps too.

Made by [Abelha Soluções](https://www.abelhasolucoes.com.br). Independent project, not affiliated with Anthropic.
