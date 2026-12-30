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

## What it does

- **Keeps to the request.** Turns your message into a checklist and flags any file changed outside it.
- **Avoids the generic AI look.** Draws palette, type, layout, motion and art direction, steering away from recent picks.
- **Tests on screen.** Opens pages at phone and desktop sizes, outlines problems in screenshots, fixes them and reruns.
- **Asks before touching old code** or running a security check of your own system.
- **Covers** PHP, Python, JavaScript, ten databases, Three.js, Godot, Unity, Android and iOS.

The scripts were tested on small PHP, SQLite and Three.js projects. The Godot, Unity, Unreal and native app guides have not been tried on a real project yet; [reports are welcome](https://github.com/abelhaoficial/abelhaskill/issues).

## Support

Free under the [MIT license](LICENSE). In Brazil you can [donate any amount with Pix](README.md#apoie-com-pix). A star helps too.

Made by [Abelha Soluções](https://www.abelhasolucoes.com.br). Independent project, not affiliated with Anthropic.
