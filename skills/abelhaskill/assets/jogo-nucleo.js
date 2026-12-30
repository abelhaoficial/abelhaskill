// Núcleo de jogo da AbelhaSkill: sem dependências e sem tela, para poder testar com Node.
// A regra do jogo fica em `atualizar` (passo fixo). O desenho só LÊ o estado, em `desenhar`.
//
//   const entrada = criarEntrada({ esquerda: ['KeyA','ArrowLeft'], direita: ['KeyD','ArrowRight'], pular: ['Space'] });
//   const laco = criarLaco({ atualizar: (dt) => mundo.passo(dt, entrada), desenhar: (alfa) => cena.desenhar(alfa) });
//   laco.iniciar();

/** Passo fixo: a física dá o mesmo resultado em celular de 60 Hz e monitor de 144 Hz. */
export function criarLaco({ atualizar, desenhar, hz = 60, maxPassos = 5, aoPausar = () => {} }) {
  const dt = 1 / hz;
  let sobra = 0, antes = null, id = 0, rodando = false;

  /** Avança `segundos` de tempo real. Os testes chamam direto, sem navegador. */
  function avancar(segundos) {
    // O teto evita a espiral: aba travada não gera centenas de passos de uma vez.
    sobra = Math.min(sobra + Math.max(0, segundos), dt * maxPassos);
    let n = 0;
    while (sobra >= dt - 1e-9) { atualizar(dt); sobra = Math.max(0, sobra - dt); n++; }
    desenhar?.(sobra / dt); // alfa 0..1: interpole entre a posição anterior e a atual
    return n;
  }
  function quadro(agora) {
    if (!rodando) return;
    if (antes !== null) avancar((agora - antes) / 1000);
    antes = agora;
    id = requestAnimationFrame(quadro);
  }
  function iniciar() { if (rodando) return; rodando = true; antes = null; id = requestAnimationFrame(quadro); }
  function parar() { rodando = false; cancelAnimationFrame(id); }
  // Ligação ou troca de aplicativo pausa o jogo; quem volta decide a hora de continuar.
  const some = () => { if (document.hidden && rodando) { parar(); aoPausar(); } };
  if (typeof document !== 'undefined') document.addEventListener('visibilitychange', some);
  return {
    avancar, iniciar, parar, get rodando() { return rodando; },
    destruir() { parar(); if (typeof document !== 'undefined') document.removeEventListener('visibilitychange', some); },
  };
}

/** Teclado, botões de toque e controle, todos virando as mesmas ações. */
export function criarEntrada(mapa, alvo = typeof window === 'undefined' ? null : window) {
  const teclas = new Set(), toques = new Map(), soltar = [];
  const novas = new Set(); // apertos ainda não consumidos: um toque rápido nunca se perde entre passos
  const daTecla = (codigo) => Object.keys(mapa).filter((a) => mapa[a].includes(codigo));
  const ouvir = (el, ev, fn, op) => { el.addEventListener(ev, fn, op); soltar.push(() => el.removeEventListener(ev, fn, op)); };
  const limpar = () => { teclas.clear(); toques.clear(); novas.clear(); };

  const apertar = (codigo, repetida = false) => {
    const acoes = daTecla(codigo);
    if (!repetida && !teclas.has(codigo)) acoes.forEach((a) => novas.add(a));
    teclas.add(codigo);
    return acoes.length > 0;
  };
  if (alvo) {
    ouvir(alvo, 'keydown', (e) => {
      if (e.target?.closest?.('input,textarea,select,button,[contenteditable]')) return;
      if (apertar(e.code, e.repeat)) e.preventDefault(); // espaço e setas não rolam a página
    });
    ouvir(alvo, 'keyup', (e) => teclas.delete(e.code));
    ouvir(alvo, 'blur', limpar); // evita personagem andando sozinho ao trocar de janela
  }
  return {
    apertar, soltarTecla: (codigo) => teclas.delete(codigo), limpar,
    /** Está segurando agora? */
    ativa: (acao) => mapa[acao].some((c) => teclas.has(c)) || [...toques.values()].includes(acao),
    /** Foi apertada desde a última consulta? Consome o aperto. Use para pular e atirar. */
    apertou: (acao) => novas.delete(acao),
    /** -1, 0 ou 1. */
    eixo(menos, mais) { return Number(this.ativa(mais)) - Number(this.ativa(menos)); },
    /** Liga um botão da tela a uma ação. Suporta vários dedos. No CSS do botão: touch-action:none */
    botao(el, acao) {
      const fim = (e) => toques.delete(e.pointerId);
      ouvir(el, 'pointerdown', (e) => {
        e.preventDefault();
        toques.set(e.pointerId, acao); novas.add(acao);
        try { el.setPointerCapture(e.pointerId); } catch { /* ponteiro já solto */ }
      });
      for (const ev of ['pointerup', 'pointercancel', 'lostpointercapture']) ouvir(el, ev, fim);
      ouvir(el, 'contextmenu', (e) => e.preventDefault());
    },
    destruir() { limpar(); soltar.forEach((f) => f()); },
  };
}

/** Sorteio com semente: a mesma semente repete a partida, o que permite reproduzir um bug. */
export function criarSorteio(semente = 1) {
  let s = semente >>> 0;
  const r = () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  return { valor: r, entre: (a, b) => a + r() * (b - a), inteiro: (a, b) => a + Math.floor(r() * (b - a + 1)),
    um: (lista) => lista[Math.floor(r() * lista.length)] };
}

/** Reaproveita objetos (tiros, faíscas) para o coletor de memória não causar engasgo. */
export function criarReserva(criar, zerar) {
  const livres = [], vivos = new Set();
  return {
    vivos,
    pegar(...a) { const o = livres.pop() ?? criar(); zerar(o, ...a); vivos.add(o); return o; },
    devolver(o) { if (vivos.delete(o)) livres.push(o); },
  };
}

/** Progresso com versão. Dado corrompido ou bloqueado nunca derruba o jogo. */
export function criarSalvamento(chave, { versao = 1, padrao, migrar = {} }, loja) {
  const abrir = () => loja ?? localStorage; // o acesso pode lançar erro em modo privado
  return {
    ler() {
      try {
        const g = JSON.parse(abrir().getItem(chave));
        if (!g || typeof g.v !== 'number' || g.v > versao) return structuredClone(padrao);
        let d = g.d;
        for (let v = g.v; v < versao; v++) d = migrar[v](d);
        return { ...structuredClone(padrao), ...d };
      } catch { return structuredClone(padrao); }
    },
    gravar(d) { try { abrir().setItem(chave, JSON.stringify({ v: versao, d })); return true; } catch { return false; } },
  };
}
