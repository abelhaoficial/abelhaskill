// Base 3D da AbelhaSkill. Requer "three" (testado com 0.188) via npm ou importmap.
// Uso:
//   <div id="cena" data-modelo="/produto.glb"><img src="/produto.webp" alt="Descrição do produto"></div>
//   import { iniciarCena } from './cena3d.js';
//   const cena = iniciarCena(document.querySelector('#cena'), { criar: (THREE) => meuObjeto });
// A <img> é o reserva: continua visível até o 3D estar pronto, e fica se ele falhar.
// Rolagem: chame cena.progresso(0..1). Ao trocar de página: cena.destruir().

export function iniciarCena(el, { criar, luz = '#ffffff', giro = Math.PI * 1.5, exposicao = 1 } = {}) {
  const calmo = matchMedia('(prefers-reduced-motion: reduce)');
  let api = null, morto = false, alvo = 0;

  // Só baixa o Three.js quando a cena está perto da tela.
  const vigia = new IntersectionObserver(([e]) => {
    if (!e.isIntersecting) return;
    vigia.disconnect();
    montar().catch((erro) => console.warn('3D indisponível, mantendo a imagem:', erro.message));
  }, { rootMargin: '300px' });
  vigia.observe(el);

  async function montar() {
    const THREE = await import('three');
    if (morto) return;
    const { RoomEnvironment } = await import('three/addons/environments/RoomEnvironment.js');
    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true }); // lança erro sem WebGL
    let objeto;
    try {
      if (criar) objeto = await criar(THREE);
      else {
        const { GLTFLoader } = await import('three/addons/loaders/GLTFLoader.js');
        objeto = (await new GLTFLoader().loadAsync(el.dataset.modelo)).scene;
      }
    } catch (erro) { renderer.dispose(); throw erro; }
    if (morto) { renderer.dispose(); return; }

    renderer.toneMapping = THREE.NeutralToneMapping; // preserva a cor da marca
    renderer.toneMappingExposure = exposicao;
    const cena = new THREE.Scene();
    const pmrem = new THREE.PMREMGenerator(renderer);
    const ambiente = pmrem.fromScene(new RoomEnvironment(), 0.04);
    cena.environment = ambiente.texture;
    cena.environmentIntensity = 0.6;
    const principal = new THREE.DirectionalLight(luz, 1.4);
    principal.position.set(3, 5, 4);
    cena.add(principal);

    // Centraliza e enquadra qualquer modelo, seja qual for a escala.
    const eixo = new THREE.Group();
    const esfera = new THREE.Box3().setFromObject(objeto).getBoundingSphere(new THREE.Sphere());
    objeto.position.sub(esfera.center);
    eixo.add(objeto);
    cena.add(eixo);
    const camera = new THREE.PerspectiveCamera(35, 1, 0.01, 1000);

    let atual = alvo, visivel = true, quadro = 0;
    const desenhar = () => { eixo.rotation.y = atual * giro; renderer.render(cena, camera); };
    // Desenha só quando algo muda: economiza bateria no celular.
    const pedir = () => { if (!quadro && visivel) quadro = requestAnimationFrame(passo); };
    const passo = () => {
      quadro = 0;
      const falta = alvo - atual;
      atual = calmo.matches || Math.abs(falta) < 0.0005 ? alvo : atual + falta * 0.12;
      desenhar();
      if (atual !== alvo) pedir();
    };
    const medir = () => {
      const w = el.clientWidth, h = el.clientHeight;
      if (!w || !h) return;
      renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
      renderer.setSize(w, h);
      camera.aspect = w / h;
      const meio = THREE.MathUtils.degToRad(camera.fov / 2);
      const menor = Math.min(meio, Math.atan(Math.tan(meio) * camera.aspect));
      const dist = (esfera.radius / Math.sin(menor)) * 1.1;
      camera.position.set(0, dist * 0.2, dist * 0.98);
      camera.near = dist / 100; camera.far = dist * 10;
      camera.lookAt(0, 0, 0);
      camera.updateProjectionMatrix();
      desenhar();
    };

    const tela = renderer.domElement;
    tela.setAttribute('aria-hidden', 'true');
    tela.style.cssText = 'position:absolute;inset:0;width:100%;height:100%';
    if (getComputedStyle(el).position === 'static') el.style.position = 'relative';
    el.append(tela);
    // opacity mantém o texto alternativo disponível para leitores de tela.
    const reserva = el.querySelector('img');
    if (reserva) reserva.style.opacity = '0';
    const tamanho = new ResizeObserver(medir);
    tamanho.observe(el);
    const presenca = new IntersectionObserver(([e]) => { visivel = e.isIntersecting; pedir(); });
    presenca.observe(el);
    medir();
    el.dataset.pronto = '1';

    api = { pedir, limpar() {
      cancelAnimationFrame(quadro); tamanho.disconnect(); presenca.disconnect();
      objeto.traverse((o) => {
        o.geometry?.dispose();
        for (const m of [o.material].flat().filter(Boolean)) {
          for (const v of Object.values(m)) if (v?.isTexture) v.dispose();
          m.dispose();
        }
      });
      ambiente.dispose(); pmrem.dispose(); renderer.dispose(); tela.remove();
      if (reserva) reserva.style.opacity = '';
    } };
  }

  return {
    progresso(p) { alvo = Math.min(1, Math.max(0, p)); api?.pedir(); },
    destruir() { morto = true; vigia.disconnect(); api?.limpar(); api = null; },
  };
}
