import * as THREE from "../vendor/three.module.js";

const container = document.getElementById("ro-3d-scene");
const status = document.getElementById("ro3d-status");
const toggleButton = document.getElementById("ro3d-flow-toggle");
const resetButton = document.getElementById("ro3d-reset");
const zoomInButton = document.getElementById("ro3d-zoom-in");
const zoomOutButton = document.getElementById("ro3d-zoom-out");

if (container && status && toggleButton && resetButton) {
  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  } catch (error) {
    console.error("La visualisation 3D WebGL n’a pas pu être initialisée.", error);
    status.textContent =
      "La 3D n’est pas disponible dans ce navigateur. Le résumé du procédé reste accessible.";
    status.setAttribute("role", "alert");
  }

  if (renderer) {
    const scene = new THREE.Scene();
    scene.background = new THREE.Color("#f4f8fd");
    const camera = new THREE.PerspectiveCamera(36, 1, 0.1, 100);
    const ambientLight = new THREE.HemisphereLight("#ffffff", "#8298b2", 2.2);
    scene.add(ambientLight);

    const keyLight = new THREE.DirectionalLight("#ffffff", 2.4);
    keyLight.position.set(-4, 8, 6);
    scene.add(keyLight);

    const fillLight = new THREE.DirectionalLight("#9edcf0", 1.1);
    fillLight.position.set(6, 4, -5);
    scene.add(fillLight);

    const materials = {
      steel: new THREE.MeshStandardMaterial({
        color: "#b7c8dc",
        metalness: 0.48,
        roughness: 0.42,
      }),
      darkSteel: new THREE.MeshStandardMaterial({
        color: "#617b99",
        metalness: 0.55,
        roughness: 0.4,
      }),
      blue: new THREE.MeshStandardMaterial({
        color: "#0572d3",
        metalness: 0.12,
        roughness: 0.35,
      }),
      cyan: new THREE.MeshStandardMaterial({
        color: "#09a9cb",
        metalness: 0.1,
        roughness: 0.35,
      }),
      orange: new THREE.MeshStandardMaterial({
        color: "#dc8b37",
        metalness: 0.1,
        roughness: 0.42,
      }),
      frame: new THREE.MeshStandardMaterial({
        color: "#dce6f1",
        metalness: 0.2,
        roughness: 0.6,
      }),
      water: new THREE.MeshStandardMaterial({
        color: "#43bce0",
        transparent: true,
        opacity: 0.78,
        roughness: 0.18,
      }),
    };

    const platform = new THREE.Mesh(
      new THREE.BoxGeometry(8.2, 0.18, 2.8),
      materials.frame,
    );
    platform.position.set(0, 0.08, 0);
    scene.add(platform);

    for (const x of [-3.6, -1.5, 1.2, 3.6]) {
      const rail = new THREE.Mesh(
        new THREE.BoxGeometry(0.08, 0.35, 0.08),
        materials.darkSteel,
      );
      rail.position.set(x, 0.34, 0.95);
      scene.add(rail);
      const farRail = rail.clone();
      farRail.position.z = -0.95;
      scene.add(farRail);
    }

    const feedTank = new THREE.Mesh(
      new THREE.CylinderGeometry(0.55, 0.55, 1.45, 32),
      materials.steel,
    );
    feedTank.position.set(-3.15, 1.05, 0);
    scene.add(feedTank);
    const feedWater = new THREE.Mesh(
      new THREE.CylinderGeometry(0.44, 0.44, 0.63, 24),
      materials.water,
    );
    feedWater.position.set(-3.15, 0.82, 0);
    scene.add(feedWater);
    const feedCap = new THREE.Mesh(
      new THREE.CylinderGeometry(0.59, 0.59, 0.1, 32),
      materials.darkSteel,
    );
    feedCap.position.set(-3.15, 1.82, 0);
    scene.add(feedCap);

    const filter = new THREE.Mesh(
      new THREE.CylinderGeometry(0.32, 0.32, 1.22, 24),
      materials.steel,
    );
    filter.position.set(-1.85, 0.91, 0);
    scene.add(filter);
    const filterTop = new THREE.Mesh(
      new THREE.SphereGeometry(0.32, 20, 12, 0, Math.PI * 2, 0, Math.PI / 2),
      materials.darkSteel,
    );
    filterTop.position.set(-1.85, 1.52, 0);
    scene.add(filterTop);

    const pumpBody = new THREE.Mesh(
      new THREE.CylinderGeometry(0.26, 0.26, 0.82, 24),
      materials.blue,
    );
    pumpBody.rotation.z = Math.PI / 2;
    pumpBody.position.set(-0.45, 0.63, 0);
    scene.add(pumpBody);
    const motor = new THREE.Mesh(
      new THREE.BoxGeometry(0.72, 0.5, 0.52),
      materials.darkSteel,
    );
    motor.position.set(-0.95, 0.58, 0);
    scene.add(motor);
    const pumpFoot = new THREE.Mesh(
      new THREE.BoxGeometry(1.05, 0.12, 0.72),
      materials.frame,
    );
    pumpFoot.position.set(-0.7, 0.31, 0);
    scene.add(pumpFoot);

    const vessels = [];
    for (let index = 0; index < 3; index += 1) {
      const vessel = new THREE.Mesh(
        new THREE.CylinderGeometry(0.22, 0.22, 2.25, 28),
        materials.steel,
      );
      vessel.rotation.z = Math.PI / 2;
      vessel.position.set(2.0, 0.64 + index * 0.55, 0);
      scene.add(vessel);
      vessels.push(vessel);

      for (const x of [0.83, 3.17]) {
        const collar = new THREE.Mesh(
          new THREE.TorusGeometry(0.225, 0.035, 8, 28),
          materials.blue,
        );
        collar.rotation.y = Math.PI / 2;
        collar.position.set(x, vessel.position.y, 0);
        scene.add(collar);
      }
    }

    function makePipe(points, material, radius = 0.065) {
      const curve = new THREE.CatmullRomCurve3(
        points.map(([x, y, z]) => new THREE.Vector3(x, y, z)),
      );
      const pipe = new THREE.Mesh(
        new THREE.TubeGeometry(curve, 48, radius, 10, false),
        material,
      );
      scene.add(pipe);
      return curve;
    }

    const flowPaths = [
      {
        curve: makePipe(
          [
            [-3.15, 0.65, 0],
            [-2.7, 0.5, 0],
            [-1.85, 0.48, 0],
            [-0.5, 0.48, 0],
            [0.82, 0.48, 0],
          ],
          materials.blue,
        ),
        material: materials.blue,
        particleCount: 6,
      },
      {
        curve: makePipe(
          [
            [1.0, 1.95, 0],
            [1.5, 2.18, 0],
            [2.4, 2.18, 0],
            [3.15, 2.18, 0],
            [3.75, 2.43, 0],
          ],
          materials.cyan,
          0.055,
        ),
        material: materials.cyan,
        particleCount: 4,
      },
      {
        curve: makePipe(
          [
            [3.18, 0.48, 0],
            [3.65, 0.48, 0],
            [3.9, 0.32, 0],
            [4.1, 0.32, 0],
          ],
          materials.orange,
          0.055,
        ),
        material: materials.orange,
        particleCount: 4,
      },
    ];

    const particles = [];
    for (const path of flowPaths) {
      for (let index = 0; index < path.particleCount; index += 1) {
        const particle = new THREE.Mesh(
          new THREE.SphereGeometry(0.09, 12, 12),
          path.material,
        );
        scene.add(particle);
        particles.push({
          mesh: particle,
          curve: path.curve,
          offset: index / path.particleCount,
        });
      }
    }

    const center = new THREE.Vector3(0, 0.85, 0);
    let theta = 0.65;
    let phi = 1.0;
    let radius = 9.5;
    let animating = !window.matchMedia(
      "(prefers-reduced-motion: reduce)",
    ).matches;
    let pointerDown = false;
    let previousPointer = { x: 0, y: 0 };
    const animationStartTime = performance.now();

    function updateCamera() {
      const spherical = new THREE.Spherical(radius, phi, theta);
      camera.position.setFromSpherical(spherical).add(center);
      camera.lookAt(center);
    }

    function resize() {
      const bounds = container.getBoundingClientRect();
      const width = Math.max(1, bounds.width);
      const height = Math.max(1, bounds.height);
      renderer.setSize(width, height, false);
      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
      camera.aspect = width / height;
      camera.updateProjectionMatrix();
    }

    function renderFrame() {
      const elapsed = (performance.now() - animationStartTime) / 1000;
      if (animating) {
        for (const particle of particles) {
          const progress = (elapsed * 0.08 + particle.offset) % 1;
          particle.mesh.position.copy(particle.curve.getPointAt(progress));
        }
      }
      renderer.render(scene, camera);
      window.requestAnimationFrame(renderFrame);
    }

    function updateAnimationButton() {
      toggleButton.setAttribute("aria-pressed", String(animating));
      toggleButton.textContent = animating
        ? "Mettre en pause le flux"
        : "Lancer l’animation du flux";
    }

    function changeZoom(amount) {
      radius = THREE.MathUtils.clamp(radius + amount, 6.5, 15);
      updateCamera();
    }

    container.replaceChildren(renderer.domElement, status);
    renderer.domElement.setAttribute("aria-hidden", "true");
    status.textContent =
      "Modèle prêt. Faites glisser pour pivoter; les commandes de zoom sont disponibles.";
    renderer.domElement.addEventListener("pointerdown", (event) => {
      pointerDown = true;
      previousPointer = { x: event.clientX, y: event.clientY };
      renderer.domElement.setPointerCapture(event.pointerId);
    });
    renderer.domElement.addEventListener("pointermove", (event) => {
      if (!pointerDown) return;
      theta -= (event.clientX - previousPointer.x) * 0.008;
      phi = THREE.MathUtils.clamp(
        phi + (event.clientY - previousPointer.y) * 0.006,
        0.28,
        Math.PI / 2 - 0.08,
      );
      previousPointer = { x: event.clientX, y: event.clientY };
      updateCamera();
    });
    renderer.domElement.addEventListener("pointerup", () => {
      pointerDown = false;
    });
    renderer.domElement.addEventListener("pointercancel", () => {
      pointerDown = false;
    });
    renderer.domElement.addEventListener(
      "wheel",
      (event) => {
        event.preventDefault();
        changeZoom(event.deltaY > 0 ? 0.45 : -0.45);
      },
      { passive: false },
    );
    toggleButton.addEventListener("click", () => {
      animating = !animating;
      updateAnimationButton();
    });
    resetButton.addEventListener("click", () => {
      theta = 0.65;
      phi = 1.0;
      radius = 9.5;
      updateCamera();
    });
    zoomInButton?.addEventListener("click", () => changeZoom(-1));
    zoomOutButton?.addEventListener("click", () => changeZoom(1));

    updateCamera();
    updateAnimationButton();
    resize();
    new ResizeObserver(resize).observe(container);
    renderFrame();
  }
}
