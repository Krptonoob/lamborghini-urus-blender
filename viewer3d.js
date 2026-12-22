import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";

const container = document.getElementById("urus-3d-canvas");
const loadingOverlay = document.getElementById("viewer-loading");
const loadingText = document.getElementById("viewer-loading-text");
const loadingBar = document.getElementById("viewer-loading-bar");

if (container) {
  initUrusShowroom();
}

function initUrusShowroom() {
  // 1. Renderer
  const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: "high-performance" });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(container.clientWidth, container.clientHeight);
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.12;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  container.appendChild(renderer.domElement);

  // 2. Scene & Studio PMREM Environment (crisp metallic clearcoat reflections!)
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x0b0d11);
  scene.fog = new THREE.FogExp2(0x0b0d11, 0.018);

  const pmrem = new THREE.PMREMGenerator(renderer);
  const envTex = pmrem.fromScene(new RoomEnvironment(), 0.035).texture;
  scene.environment = envTex;
  scene.environmentIntensity = 0.92;

  // 3. Camera & Smooth OrbitControls
  const camera = new THREE.PerspectiveCamera(40, container.clientWidth / container.clientHeight, 0.08, 220);
  camera.position.set(-4.6, 1.85, -5.2);

  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.dampingFactor = 0.065;
  controls.target.set(0, 0.78, 0);
  controls.minDistance = 0.55;
  controls.maxDistance = 18.0;
  controls.maxPolarAngle = Math.PI * 0.492; // Never clip below asphalt road!
  controls.autoRotate = false;
  controls.autoRotateSpeed = 0.85;

  // 4. Golden-Hour Commercial Lighting Rig
  const hemi = new THREE.HemisphereLight(0xfff1dc, 0x1c2028, 0.65);
  scene.add(hemi);

  const sun = new THREE.DirectionalLight(0xffe7c4, 2.4);
  sun.position.set(-10, 11, -9);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  sun.shadow.camera.near = 2;
  sun.shadow.camera.far = 36;
  sun.shadow.camera.left = -5.5;
  sun.shadow.camera.right = 5.5;
  sun.shadow.camera.top = 5.5;
  sun.shadow.camera.bottom = -5.5;
  sun.shadow.bias = -0.0005;
  scene.add(sun);

  const rim = new THREE.DirectionalLight(0x9ec5ff, 0.95);
  rim.position.set(8, 5, 10);
  scene.add(rim);

  // Real forward headlight spot beams attached to vehicle scene
  const hlSpotL = new THREE.SpotLight(0xeef5ff, 0, 28, Math.PI * 0.24, 0.55, 1.4);
  hlSpotL.position.set(-0.68, 0.78, -2.42);
  hlSpotL.target.position.set(-0.68, 0.0, -14.0);
  scene.add(hlSpotL, hlSpotL.target);

  const hlSpotR = new THREE.SpotLight(0xeef5ff, 0, 28, Math.PI * 0.24, 0.55, 1.4);
  hlSpotR.position.set(0.68, 0.78, -2.42);
  hlSpotR.target.position.set(0.68, 0.0, -14.0);
  scene.add(hlSpotR, hlSpotR.target);

  // 5. Scrolling Procedural Asphalt Proving-Ground Road + Side Light Poles (real driving sensation!)
  const roadTex = createAsphaltRoadTexture();
  roadTex.wrapS = THREE.RepeatWrapping;
  roadTex.wrapT = THREE.RepeatWrapping;
  roadTex.repeat.set(1, 14);
  roadTex.anisotropy = 8;

  const roadGeo = new THREE.PlaneGeometry(14, 140);
  const roadMat = new THREE.MeshStandardMaterial({
    map: roadTex,
    roughness: 0.72,
    metalness: 0.08,
  });
  const roadMesh = new THREE.Mesh(roadGeo, roadMat);
  roadMesh.rotation.x = -Math.PI / 2;
  roadMesh.position.y = 0.0;
  roadMesh.receiveShadow = true;
  scene.add(roadMesh);

  // Subtle dark ground apron outside asphalt
  const apronGeo = new THREE.PlaneGeometry(240, 240);
  const apronMat = new THREE.MeshStandardMaterial({ color: 0x0b0d11, roughness: 0.95, metalness: 0.0 });
  const apron = new THREE.Mesh(apronGeo, apronMat);
  apron.rotation.x = -Math.PI / 2;
  apron.position.y = -0.015;
  scene.add(apron);

  // Scrolling Minimalist Highway LED Light Poles (creates unmistakable speed parallax when driving!)
  const poleGroup = new THREE.Group();
  scene.add(poleGroup);
  const poleMat = new THREE.MeshStandardMaterial({ color: 0x1a1d22, roughness: 0.5, metalness: 0.6 });
  const lampMat = new THREE.MeshStandardMaterial({ color: 0xfff0d4, emissive: 0xffd9a0, emissiveIntensity: 3.5 });
  const poleSpacing = 18;
  const poleCount = 8;
  const poles = [];
  for (let i = 0; i < poleCount; i++) {
    const zBase = -63 + i * poleSpacing;
    for (const side of [-1, 1]) {
      const unit = new THREE.Group();
      const mast = new THREE.Mesh(new THREE.BoxGeometry(0.14, 6.8, 0.14), poleMat);
      mast.position.set(side * 6.8, 3.4, 0);
      const arm = new THREE.Mesh(new THREE.BoxGeometry(2.4, 0.12, 0.12), poleMat);
      arm.position.set(side * 5.65, 6.74, 0);
      const lamp = new THREE.Mesh(new THREE.BoxGeometry(1.5, 0.05, 0.10), lampMat);
      lamp.position.set(side * 5.2, 6.66, 0);
      unit.add(mast, arm, lamp);
      unit.position.z = zBase;
      poleGroup.add(unit);
      poles.push(unit);
    }
  }

  // 6. Vehicle Rig State & References
  const rig = {
    master: null,
    chassis: null,
    wheels: { FL: null, FR: null, RL: null, RR: null },
    steer: { FL: null, FR: null },
    steeringWheel: null,
    mats: {
      paint: null,
      caliper: null,
      drl: null,
      headlight: null,
      taillight: null,
      brake: null,
      screens: [],
    },
  };

  const state = {
    speedKmh: 0,
    targetSpeedKmh: 0,
    steerDeg: 0,
    targetSteerDeg: 0,
    wheelSpinRad: 0,
    pitch: 0,
    pitchV: 0,
    roll: 0,
    rollV: 0,
    heave: 0,
    heaveV: 0,
    rideHeightOffset: 0.0, // CORSA = 0.0, STRADA = +0.028, TERRA = +0.060
    lightsOn: true,
    brakesManual: false,
    revTimer: 0,
    keys: { w: false, s: false, a: false, d: false, space: false },
    camTransition: null,
  };

  // Load our exact modeled Lamborghini Urus (.glb)!
  const loader = new GLTFLoader();
  loader.load(
    "lamborghini_urus.glb",
    (gltf) => {
      const root = gltf.scene;
      scene.add(root);

      root.traverse((obj) => {
        if (obj.isMesh) {
          obj.castShadow = true;
          obj.receiveShadow = true;
          const mats = Array.isArray(obj.material) ? obj.material : [obj.material];
          mats.forEach((m) => {
            if (!m) return;
            if (m.name === "MAT_Paint_GialloAuge") {
              rig.mats.paint = m;
              m.envMapIntensity = 1.35;
            } else if (m.name === "MAT_BrakeCaliper") {
              rig.mats.caliper = m;
            } else if (m.name === "MAT_LED_DRL") {
              rig.mats.drl = m;
            } else if (m.name === "MAT_LED_Headlight") {
              rig.mats.headlight = m;
            } else if (m.name === "MAT_LED_Taillight") {
              rig.mats.taillight = m;
            } else if (m.name === "MAT_LED_Brake") {
              rig.mats.brake = m;
            } else if (m.name.startsWith("MAT_Screen_")) {
              rig.mats.screens.push(m);
            } else if (m.name === "MAT_AutoGlass" || m.name === "MAT_HeadlightGlass" || m.name === "MAT_TaillightGlass") {
              m.depthWrite = false;
              m.envMapIntensity = 1.4;
            }
          });
        }
        // Bind our exact Blender rig controllers!
        if (obj.name === "URUS_MASTER_CTRL") rig.master = obj;
        if (obj.name === "URUS_CHASSIS_RIG") rig.chassis = obj;
        if (obj.name === "CTRL_WheelSpin_FL") rig.wheels.FL = obj;
        if (obj.name === "CTRL_WheelSpin_FR") rig.wheels.FR = obj;
        if (obj.name === "CTRL_WheelSpin_RL") rig.wheels.RL = obj;
        if (obj.name === "CTRL_WheelSpin_RR") rig.wheels.RR = obj;
        if (obj.name === "CTRL_SteerPivot_FL") rig.steer.FL = obj;
        if (obj.name === "CTRL_SteerPivot_FR") rig.steer.FR = obj;
        if (obj.name === "Interior_SteeringWheel_Pivot") {
          rig.steeringWheel = obj;
          obj.rotation.order = "XZY";
        }
      });

      applyLights();
      if (loadingOverlay) loadingOverlay.classList.add("is-hidden");
    },
    (xhr) => {
      if (xhr.total && loadingBar && loadingText) {
        const pct = Math.min(100, Math.round((xhr.loaded / xhr.total) * 100));
        loadingBar.style.width = `${pct}%`;
        loadingText.textContent = `Loading modeled Urus 3D mesh… ${pct}%`;
      }
    },
    (err) => {
      console.error("GLB load error:", err);
      if (loadingText) loadingText.textContent = "Unable to load 3D model. Reload page to retry.";
    }
  );

  // 7. Interactive UI Bindings
  const speedSlider = document.getElementById("ctrl-speed");
  const speedVal = document.getElementById("ctrl-speed-val");
  const steerSlider = document.getElementById("ctrl-steer");
  const steerVal = document.getElementById("ctrl-steer-val");
  const hudSpeed = document.getElementById("hud-speed");
  const hudSteer = document.getElementById("hud-steer");
  const hudGear = document.getElementById("hud-gear");
  const hudRpm = document.getElementById("hud-rpm");
  const hudDynamics = document.getElementById("hud-dynamics");

  function setTargetSpeed(kmh) {
    state.targetSpeedKmh = Math.max(-25, Math.min(140, kmh));
    if (speedSlider) speedSlider.value = String(Math.round(state.targetSpeedKmh));
    if (speedVal) speedVal.textContent = `${Math.round(state.targetSpeedKmh)} km/h`;
  }

  function setTargetSteer(deg) {
    state.targetSteerDeg = Math.max(-26, Math.min(26, deg));
    if (steerSlider) steerSlider.value = String(Math.round(state.targetSteerDeg));
    if (steerVal) steerVal.textContent = `${Math.round(state.targetSteerDeg)}°`;
  }

  if (speedSlider) {
    speedSlider.addEventListener("input", () => setTargetSpeed(parseFloat(speedSlider.value)));
  }
  if (steerSlider) {
    steerSlider.addEventListener("input", () => setTargetSteer(parseFloat(steerSlider.value)));
  }

  // Quick Drive Preset Buttons
  document.querySelectorAll("[data-drive-speed]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const spd = parseFloat(btn.dataset.driveSpeed);
      setTargetSpeed(spd);
      document.querySelectorAll("[data-drive-speed]").forEach((b) => b.classList.toggle("is-active", b === btn));
    });
  });

  // Lights & V8 Rev & Bump Impulse
  const btnLights = document.getElementById("ctrl-lights");
  if (btnLights) {
    btnLights.addEventListener("click", () => {
      state.lightsOn = !state.lightsOn;
      btnLights.classList.toggle("is-active", state.lightsOn);
      btnLights.textContent = state.lightsOn ? "Lights: On" : "Lights: Off";
      applyLights();
    });
  }

  const btnBrake = document.getElementById("ctrl-brake");
  if (btnBrake) {
    btnBrake.addEventListener("click", () => {
      state.brakesManual = !state.brakesManual;
      btnBrake.classList.toggle("is-active", state.brakesManual);
      if (state.brakesManual) setTargetSpeed(0);
    });
  }

  const btnRev = document.getElementById("ctrl-rev");
  if (btnRev) {
    btnRev.addEventListener("click", () => {
      state.revTimer = 1.1;
      state.heaveV += 0.14;
      state.rollV += 0.22;
    });
  }

  const btnBump = document.getElementById("ctrl-bump");
  if (btnBump) {
    btnBump.addEventListener("click", () => {
      state.heaveV -= 0.55;
      state.pitchV += 0.28;
    });
  }

  // ANIMA Ride Height Presets
  document.querySelectorAll("[data-ride-height]").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.rideHeightOffset = parseFloat(btn.dataset.rideHeight || "0");
      document.querySelectorAll("[data-ride-height]").forEach((b) => b.classList.toggle("is-active", b === btn));
    });
  });

  // Authentic Lamborghini Paint Swatches
  document.querySelectorAll("[data-paint-hex]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const hex = btn.dataset.paintHex;
      if (rig.mats.paint && hex) {
        rig.mats.paint.color.set(hex);
      }
      document.querySelectorAll("[data-paint-hex]").forEach((b) => b.classList.toggle("is-active", b === btn));
    });
  });

  // Camera Presets (smooth fly-to animation!)
  const camPresets = {
    hero:     { pos: [-4.6, 1.85, -5.2], target: [0.0, 0.78, 0.0] },
    front:    { pos: [1.9,  1.12, -5.8], target: [0.0, 0.70, -1.2] },
    rear:     { pos: [-2.6, 1.25,  5.6], target: [0.0, 0.78,  1.2] },
    wheel:    { pos: [-2.25, 0.48, -2.05], target: [-0.855, 0.40, -1.5015] },
    cockpit:  { pos: [0.14, 1.20,  0.54], target: [-0.18, 0.96, -0.45] },
    overhead: { pos: [-2.8, 6.8,   3.2], target: [0.0, 0.65,  0.0] },
  };

  document.querySelectorAll("[data-cam-preset]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const p = camPresets[btn.dataset.camPreset];
      if (!p) return;
      controls.autoRotate = false;
      const autoBtn = document.getElementById("ctrl-autorotate");
      if (autoBtn) autoBtn.classList.remove("is-active");
      state.camTransition = {
        startPos: camera.position.clone(),
        endPos: new THREE.Vector3(...p.pos),
        startTgt: controls.target.clone(),
        endTgt: new THREE.Vector3(...p.target),
        t: 0,
      };
      document.querySelectorAll("[data-cam-preset]").forEach((b) => b.classList.toggle("is-active", b === btn));
    });
  });

  const autoRotBtn = document.getElementById("ctrl-autorotate");
  if (autoRotBtn) {
    autoRotBtn.addEventListener("click", () => {
      controls.autoRotate = !controls.autoRotate;
      autoRotBtn.classList.toggle("is-active", controls.autoRotate);
    });
  }

  // Keyboard Driving (W/S/A/D or Arrows + Spacebar Brake when focused/hovering viewer)
  let viewerActive = false;
  container.addEventListener("pointerenter", () => { viewerActive = true; });
  container.addEventListener("pointerleave", () => { viewerActive = false; });

  window.addEventListener("keydown", (e) => {
    if (!viewerActive) return;
    const k = e.key.toLowerCase();
    if (["w", "s", "a", "d", " ", "arrowup", "arrowdown", "arrowleft", "arrowright"].includes(k)) {
      if (k === "w" || k === "arrowup") state.keys.w = true;
      if (k === "s" || k === "arrowdown") state.keys.s = true;
      if (k === "a" || k === "arrowleft") state.keys.a = true;
      if (k === "d" || k === "arrowright") state.keys.d = true;
      if (k === " ") {
        state.keys.space = true;
        e.preventDefault();
      }
    }
  });

  window.addEventListener("keyup", (e) => {
    const k = e.key.toLowerCase();
    if (k === "w" || k === "arrowup") state.keys.w = false;
    if (k === "s" || k === "arrowdown") state.keys.s = false;
    if (k === "a" || k === "arrowleft") state.keys.a = false;
    if (k === "d" || k === "arrowright") state.keys.d = false;
    if (k === " ") state.keys.space = false;
  });

  function applyLights() {
    const on = state.lightsOn;
    if (rig.mats.drl) rig.mats.drl.emissiveIntensity = on ? 4.5 : 0.05;
    if (rig.mats.headlight) rig.mats.headlight.emissiveIntensity = on ? 5.2 : 0.05;
    if (rig.mats.taillight) rig.mats.taillight.emissiveIntensity = on ? 3.8 : 0.05;
    rig.mats.screens.forEach((m) => { m.emissiveIntensity = on ? 2.2 : 0.05; });
    hlSpotL.intensity = on ? 42 : 0;
    hlSpotR.intensity = on ? 42 : 0;
  }

  // 8. Real-Time 60 FPS Vehicle Physics & Render Loop
  const clock = new THREE.Clock();
  const WHEELBASE = 3.003;
  const HALF_TRACK = 0.855;
  const TIRE_RADIUS = 0.392;

  function animate() {
    requestAnimationFrame(animate);
    const dt = Math.min(0.05, clock.getDelta());

    // Keyboard live driving adjustments
    if (state.keys.w) setTargetSpeed(state.targetSpeedKmh + 55 * dt);
    if (state.keys.s) setTargetSpeed(state.targetSpeedKmh - 65 * dt);
    if (state.keys.space) setTargetSpeed(0);
    if (state.keys.a) setTargetSteer(state.targetSteerDeg + 55 * dt);
    else if (state.keys.d) setTargetSteer(state.targetSteerDeg - 55 * dt);

    // Smooth longitudinal acceleration / braking dynamics
    const prevSpeedMs = state.speedKmh / 3.6;
    const isHardBrake = state.keys.space || state.brakesManual || (state.targetSpeedKmh < state.speedKmh - 2.0 && state.speedKmh > 1.0);
    const accelRate = isHardBrake ? 2.8 : 1.6;
    state.speedKmh += (state.targetSpeedKmh - state.speedKmh) * Math.min(1, accelRate * dt * 2.2);
    if (Math.abs(state.speedKmh) < 0.15 && Math.abs(state.targetSpeedKmh) < 0.15) state.speedKmh = 0;

    const vMs = state.speedKmh / 3.6;
    const aLong = (vMs - prevSpeedMs) / Math.max(dt, 1e-4);

    // Smooth steering response
    state.steerDeg += (state.targetSteerDeg - state.steerDeg) * Math.min(1, 8.5 * dt);
    const steerRad = THREE.MathUtils.degToRad(state.steerDeg);

    // Exact circumference-locked wheel spin (negative X rotation rolls forward along -Z!)
    const ds = vMs * dt;
    state.wheelSpinRad -= ds / TIRE_RADIUS;

    if (rig.wheels.FL) rig.wheels.FL.rotation.x = state.wheelSpinRad;
    if (rig.wheels.FR) rig.wheels.FR.rotation.x = state.wheelSpinRad;
    if (rig.wheels.RL) rig.wheels.RL.rotation.x = state.wheelSpinRad;
    if (rig.wheels.RR) rig.wheels.RR.rotation.x = state.wheelSpinRad;

    // Exact Ackermann front steering (+Y turns left, -Y turns right)
    const kappa = Math.tan(steerRad) / WHEELBASE;
    const flSteer = Math.atan((WHEELBASE * kappa) / Math.max(0.25, 1.0 - kappa * HALF_TRACK));
    const frSteer = Math.atan((WHEELBASE * kappa) / Math.max(0.25, 1.0 + kappa * HALF_TRACK));
    if (rig.steer.FL) rig.steer.FL.rotation.y = flSteer;
    if (rig.steer.FR) rig.steer.FR.rotation.y = frSteer;

    // Synchronized interior flat-bottom steering wheel rotation!
    if (rig.steeringWheel) {
      rig.steeringWheel.rotation.x = THREE.MathUtils.degToRad(-20);
      rig.steeringWheel.rotation.z = steerRad * 10.5;
    }

    // Second-order spring-damper chassis physics (pitch squat/dive, cornering roll, ride height + V8 rev shudder!)
    const targetPitch = THREE.MathUtils.clamp(0.0022 * aLong, -0.042, 0.038);
    const aLat = (vMs * vMs) * kappa;
    const targetRoll = THREE.MathUtils.clamp(-0.0024 * aLat, -0.048, 0.048);
    const aeroDrop = -0.012 * Math.pow(vMs / 38.0, 2);
    const roadMicro = Math.sin(state.wheelSpinRad * 1.4) * 0.0025 * Math.min(1, Math.abs(vMs) / 8.0);
    const targetHeave = state.rideHeightOffset + aeroDrop + roadMicro;

    const wnP = 11.0, zP = 0.56;
    state.pitchV += ((wnP * wnP) * (targetPitch - state.pitch) - 2 * zP * wnP * state.pitchV) * dt;
    state.pitch += state.pitchV * dt;

    const wnR = 11.5, zR = 0.60;
    state.rollV += ((wnR * wnR) * (targetRoll - state.roll) - 2 * zR * wnR * state.rollV) * dt;
    state.roll += state.rollV * dt;

    const wnH = 13.5, zH = 0.48;
    state.heaveV += ((wnH * wnH) * (targetHeave - state.heave) - 2 * zH * wnH * state.heaveV) * dt;
    state.heave += state.heaveV * dt;

    // V8 Twin-Turbo Startup / Rev Vibration
    let revHeave = 0, revRoll = 0;
    if (state.revTimer > 0) {
      state.revTimer = Math.max(0, state.revTimer - dt);
      const env = state.revTimer;
      revHeave = 0.005 * env * Math.sin(state.revTimer * 75);
      revRoll = 0.012 * env * Math.cos(state.revTimer * 62);
    }

    if (rig.chassis) {
      rig.chassis.position.y = state.heave + revHeave;
      rig.chassis.rotation.x = state.pitch;
      rig.chassis.rotation.z = state.roll + revRoll;
    }

    // Dynamic Brake Light Illumination (flares crimson automatically when decelerating or holding brake!)
    if (rig.mats.brake) {
      const brakingNow = state.brakesManual || state.keys.space || (aLong < -1.5 && state.speedKmh > 0.5);
      rig.mats.brake.emissiveIntensity = brakingNow ? 7.5 : (state.lightsOn ? 0.35 : 0.05);
    }

    // Scroll proving-ground asphalt & roadside LED light poles at exact speed vMs!
    if (Math.abs(ds) > 1e-6) {
      roadTex.offset.y -= ds / 10.0;
      const totalSpan = poleCount * poleSpacing;
      poles.forEach((p) => {
        p.position.z += ds;
        if (p.position.z > totalSpan * 0.5) p.position.z -= totalSpan;
        if (p.position.z < -totalSpan * 0.5) p.position.z += totalSpan;
      });
    }

    // Smooth camera preset fly-to interpolation
    if (state.camTransition) {
      state.camTransition.t = Math.min(1, state.camTransition.t + dt * 2.4);
      const s = state.camTransition.t;
      const ease = 1 - Math.pow(1 - s, 3);
      camera.position.lerpVectors(state.camTransition.startPos, state.camTransition.endPos, ease);
      controls.target.lerpVectors(state.camTransition.startTgt, state.camTransition.endTgt, ease);
      if (s >= 1) state.camTransition = null;
    }

    // Update live telemetry HUD
    const absKmh = Math.abs(state.speedKmh);
    const wheelRpm = Math.round((Math.abs(vMs) / (2 * Math.PI * TIRE_RADIUS)) * 60);
    let gear = "P";
    if (state.speedKmh < -0.4) gear = "R";
    else if (absKmh > 0.4) {
      if (absKmh < 32) gear = "1";
      else if (absKmh < 62) gear = "2";
      else if (absKmh < 96) gear = "3";
      else if (absKmh < 126) gear = "4";
      else gear = "5";
    }
    if (hudSpeed) hudSpeed.textContent = `${Math.round(absKmh)} km/h`;
    if (hudSteer) hudSteer.textContent = `${state.steerDeg >= 0 ? "+" : ""}${state.steerDeg.toFixed(1)}°`;
    if (hudGear) hudGear.textContent = gear;
    if (hudRpm) hudRpm.textContent = `${wheelRpm} RPM`;
    if (hudDynamics) {
      const pDeg = THREE.MathUtils.radToDeg(state.pitch).toFixed(1);
      const rDeg = THREE.MathUtils.radToDeg(state.roll).toFixed(1);
      hudDynamics.textContent = `P ${pDeg}° · R ${rDeg}°`;
    }

    controls.update();
    renderer.render(scene, camera);
  }

  animate();

  // Resize listener
  window.addEventListener("resize", () => {
    if (!container) return;
    const w = container.clientWidth;
    const h = container.clientHeight;
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    renderer.setSize(w, h);
  });
}

function createAsphaltRoadTexture() {
  const c = document.createElement("canvas");
  c.width = 512;
  c.height = 512;
  const ctx = c.getContext("2d");

  // Dark motorsport asphalt base
  ctx.fillStyle = "#181a1f";
  ctx.fillRect(0, 0, 512, 512);

  // Subtle mineral aggregate grain
  for (let i = 0; i < 14000; i++) {
    const x = Math.random() * 512;
    const y = Math.random() * 512;
    const g = 18 + Math.floor(Math.random() * 24);
    ctx.fillStyle = `rgb(${g},${g + 1},${g + 3})`;
    ctx.fillRect(x, y, 2, 2);
  }

  // Subtle tire rubber wear lanes
  ctx.fillStyle = "rgba(8, 9, 12, 0.35)";
  ctx.fillRect(156, 0, 48, 512);
  ctx.fillRect(308, 0, 48, 512);

  // Solid crisp white edge lines
  ctx.fillStyle = "rgba(235, 238, 242, 0.85)";
  ctx.fillRect(28, 0, 8, 512);
  ctx.fillRect(476, 0, 8, 512);

  // Dashed center lane marking
  ctx.fillStyle = "rgba(235, 238, 242, 0.78)";
  ctx.fillRect(253, 40, 6, 180);
  ctx.fillRect(253, 296, 6, 180);

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}
