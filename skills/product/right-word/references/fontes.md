# Fontes

Gerado a partir de `scripts/termos.py`.

## @poteto (Lauren): “learn new words”

https://x.com/poteto/status/2128224903812006072

“You can only ask for what you can imagine”: 12 palavras de jogo, animação e sistemas (coyote time, hitstop…).

## @chenchengpro (陈成): “Compiled 57 words that can make your product better”

https://x.com/chenchengpro/status/2128692083011789077

Resposta ao post do poteto: 57 termos em 8 grupos (resposta, movimento, navegação, erro, visual, texto, produto e palavras de sistema que vazam para a UI).

## @vineerpasam (Vineer): “the words that turn AI slop into production code”

https://x.com/vineerpasam/status/2128536866387636702

Cards com dumb prompt → smart prompt, a ideia e “You've met it” para termos de engenharia (idempotent, invariant, tracer bullet…).

## @vineerpasam (Vineer): “the words that stop AI from building ugly UIs”

https://x.com/vineerpasam/status/2128862314304823655

Segunda série de cards dumb → smart, agora de layout: visual hierarchy, whitespace, 8-point grid e type scale.

## @noah_z_zhang: o glossário como “a única skill”

https://x.com/noah_z_zhang/status/2128679297741095391

Apresenta o software-craft-glossary como a skill que junta tudo, a partir da lista do poteto e das explicações do Vineer.

## software-craft-glossary (Learnmore-smart, MIT)

https://github.com/Learnmore-smart/software-craft-glossary

~110 termos com Meaning · Use · Ask · Moves · Verify · Adjacent.

## Lista de 57: o que está no glossário

Os termos da lista do @chenchengpro que já existiam no software-craft-glossary ficam lá:

- skeleton screen, stale-while-revalidate: glossario/ux/async-states-and-feedback.md
- rubber-banding, hitstop / juice: glossario/ux/interaction-and-motion.md (juice = Hitstop + Impact frame)
- spatial continuity: Transform-origin (aqui) e Spatial consistency no glossário
- reduced motion: glossario/ux/accessibility-and-inclusion.md
- affordance / signifier, recognition over recall, Hick's law, Fitts's law, Jakob's law, mental model: glossario/ux/perception-and-cognition.md
- layout shift (CLS): glossario/ux/layout-stability.md
- aha moment: Time to value (aqui)
- race condition: glossario/systems/concurrency-and-progress.md (last-write-wins aqui)
- tail latency (p99), backpressure, eventual consistency: glossario/systems/ e glossario/resilience/

## Referências por termo

- [Laws of UX: Doherty threshold](https://lawsofux.com/doherty-threshold/)
- [Nielsen: response time limits (0,1 s · 1 s · 10 s)](https://www.nngroup.com/articles/response-times-3-important-limits/)
- [The Pragmatic Programmer: tracer bullets](https://pragprog.com/titles/tpp20/the-pragmatic-programmer-20th-anniversary-edition/)
- [Matt Pocock: tracer bullets para agentes](https://www.aihero.dev/tracer-bullets)
- [John Ousterhout: A Philosophy of Software Design (deep modules)](https://web.stanford.edu/~ouster/cgi-bin/book.php)
- [Michael Feathers: Working Effectively with Legacy Code (seams)](https://www.oreilly.com/library/view/working-effectively-with/0131177052/)
- [Marc Brooker (AWS): exponential backoff and jitter](https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/)
- [Emil Kowalski: animations.dev e skills](https://github.com/emilkowalski/skills)
- [Stripe: friction logs](https://stripe.com/blog/friction-logging)
- [Kahneman: peak-end rule](https://en.wikipedia.org/wiki/Peak%E2%80%93end_rule)
- [Kano model](https://en.wikipedia.org/wiki/Kano_model)
- [Poka-yoke (Shigeo Shingo)](https://en.wikipedia.org/wiki/Poka-yoke)
- [Ink & Switch: local-first software](https://www.inkandswitch.com/local-first/)
- [TanStack Oracles (leis → oráculo)](https://github.com/TanStack)

## Licença

As definições, os exemplos e os prompts foram escritos para esta skill; não são cópia dos posts.
A pasta `glossario/` é o software-craft-glossary (MIT), com a licença em `glossario/LICENSE`.
