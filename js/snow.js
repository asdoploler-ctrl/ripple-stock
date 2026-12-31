// Создаёт лёгкий слой снега и сохраняет движение при изменениях экрана.
(function () {
  const canvas = document.createElement('canvas');
  const context = canvas.getContext('2d', { alpha: true });
  if (!context) return;

  canvas.className = 'snowfall-canvas';
  canvas.setAttribute('aria-hidden', 'true');
  document.body.appendChild(canvas);

  let flakes = [];
  let viewWidth = 0;
  let viewHeight = 0;
  let pixelRatio = 1;
  let lastTime = 0;

  // Создаёт маленькие снежинки с разной скоростью и направлением.
  function createFlakes() {
    const isSmallScreen = window.innerWidth <= 768;
    const count = isSmallScreen
      ? Math.max(12, Math.round(viewWidth / 30))
      : Math.min(38, Math.max(22, Math.round(viewWidth / 40)));

    flakes = Array.from({ length: count }, function () {
      return {
        x: Math.random() * viewWidth,
        y: Math.random() * viewHeight,
        size: 2.2 + Math.random() * 2.8,
        speed: 10 + Math.random() * 13,
        drift: -4 + Math.random() * 8,
        sway: Math.random() * Math.PI * 2,
        swaySpeed: 0.45 + Math.random() * 0.55,
        rotation: Math.random() * Math.PI,
        opacity: 0.2 + Math.random() * 0.32
      };
    });
  }

  // Подгоняет разрешение canvas и сохраняет положение уже летящих снежинок.
  function syncCanvasSize() {
    const nextWidth = Math.max(1, window.innerWidth);
    const nextHeight = Math.max(1, window.innerHeight);
    const nextPixelRatio = Math.min(window.devicePixelRatio || 1, 1.25);

    if (nextWidth === viewWidth && nextHeight === viewHeight && nextPixelRatio === pixelRatio) return;

    const scaleX = viewWidth ? nextWidth / viewWidth : 1;
    const heightChangedWithLayout = viewHeight && Math.abs(nextHeight - viewHeight) > 160;
    const scaleY = heightChangedWithLayout ? nextHeight / viewHeight : 1;
    const needsFlakes = flakes.length === 0;

    viewWidth = nextWidth;
    viewHeight = nextHeight;
    pixelRatio = nextPixelRatio;
    canvas.width = Math.round(viewWidth * pixelRatio);
    canvas.height = Math.round(viewHeight * pixelRatio);
    context.setTransform(pixelRatio, 0, 0, pixelRatio, 0, 0);

    if (needsFlakes) {
      createFlakes();
      return;
    }

    flakes.forEach(function (flake) {
      flake.x *= scaleX;
      flake.y *= scaleY;
    });
  }

  // Рисует снежинку из трёх пересекающихся линий.
  function drawFlake(flake) {
    context.strokeStyle = 'rgba(255, 255, 255, ' + flake.opacity + ')';
    context.lineWidth = 0.8;
    context.lineCap = 'round';
    context.beginPath();

    for (let arm = 0; arm < 3; arm += 1) {
      const angle = flake.rotation + arm * Math.PI / 3;
      const offsetX = Math.cos(angle) * flake.size;
      const offsetY = Math.sin(angle) * flake.size;
      context.moveTo(flake.x - offsetX, flake.y - offsetY);
      context.lineTo(flake.x + offsetX, flake.y + offsetY);
    }

    context.stroke();
  }

  // Непрерывно двигает и рисует снежинки без общего сброса.
  function animate(time) {
    syncCanvasSize();
    context.clearRect(0, 0, viewWidth, viewHeight);

    const delta = lastTime ? Math.min((time - lastTime) / 1000, 0.04) : 0;
    lastTime = time;

    flakes.forEach(function (flake) {
      flake.y += flake.speed * delta;
      flake.sway += flake.swaySpeed * delta;
      flake.rotation += 0.08 * delta;
      flake.x += (flake.drift + Math.sin(flake.sway) * 3) * delta;

      if (flake.y > viewHeight + flake.size) {
        flake.y = -flake.size;
        flake.x = Math.random() * viewWidth;
      }
      if (flake.x < -flake.size) flake.x = viewWidth + flake.size;
      if (flake.x > viewWidth + flake.size) flake.x = -flake.size;

      drawFlake(flake);
    });

    window.requestAnimationFrame(animate);
  }

  syncCanvasSize();
  window.addEventListener('resize', syncCanvasSize, { passive: true });
  window.requestAnimationFrame(animate);
})();
