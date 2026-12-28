// Создаёт лёгкий слой падающих снежинок на всех страницах сайта.
(function () {
  const canvas = document.createElement('canvas');
  const context = canvas.getContext('2d');
  if (!context) return;

  canvas.className = 'snowfall-canvas';
  canvas.setAttribute('aria-hidden', 'true');
  document.body.appendChild(canvas);

  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  let flakes = [];
  let frameId = 0;
  let lastTime = 0;
  let resizeTimer = 0;
  let viewWidth = window.innerWidth;
  let viewHeight = window.innerHeight;
  let pixelRatio = 1;

  // Рисует одну маленькую шестилучевую снежинку.
  function drawFlake(flake) {
    context.save();
    context.translate(flake.x, flake.y);
    context.rotate(flake.rotation);
    context.strokeStyle = 'rgba(255, 255, 255, ' + flake.opacity + ')';
    context.lineWidth = flake.size * 0.22;
    context.lineCap = 'round';

    for (let arm = 0; arm < 6; arm += 1) {
      context.rotate(Math.PI / 3);
      context.beginPath();
      context.moveTo(0, 0);
      context.lineTo(0, flake.size);
      context.moveTo(0, flake.size * 0.56);
      context.lineTo(-flake.size * 0.22, flake.size * 0.76);
      context.moveTo(0, flake.size * 0.56);
      context.lineTo(flake.size * 0.22, flake.size * 0.76);
      context.stroke();
    }

    context.restore();
  }

  // Подбирает умеренное количество снежинок под размер экрана.
  function createFlakes() {
    const isSmallScreen = window.matchMedia('(max-width: 768px)').matches;
    const count = isSmallScreen
      ? Math.max(12, Math.round(viewWidth / 28))
      : Math.min(42, Math.max(24, Math.round(viewWidth / 34)));

    flakes = Array.from({ length: count }, function () {
      return {
        x: Math.random() * viewWidth,
        y: Math.random() * viewHeight,
        size: 2.2 + Math.random() * 3.4,
        speed: 9 + Math.random() * 15,
        opacity: 0.22 + Math.random() * 0.35,
        drift: -5 + Math.random() * 10,
        sway: Math.random() * Math.PI * 2,
        rotation: Math.random() * Math.PI
      };
    });
  }

  // Подгоняет резкость canvas под экран и размещает снежинки.
  function resizeCanvas() {
    viewWidth = window.innerWidth;
    viewHeight = window.innerHeight;
    pixelRatio = Math.min(window.devicePixelRatio || 1, 1.5);
    canvas.width = Math.round(viewWidth * pixelRatio);
    canvas.height = Math.round(viewHeight * pixelRatio);
    context.setTransform(pixelRatio, 0, 0, pixelRatio, 0, 0);
    createFlakes();
    drawFrame(0, true);
  }

  // Обновляет положение снежинок и рисует следующий кадр.
  function drawFrame(time, isStaticFrame) {
    context.clearRect(0, 0, viewWidth, viewHeight);
    const delta = lastTime ? Math.min((time - lastTime) / 1000, 0.04) : 0;
    lastTime = time;

    flakes.forEach(function (flake) {
      if (!isStaticFrame && delta) {
        flake.y += flake.speed * delta;
        flake.x += (flake.drift + Math.sin(time / 1300 + flake.sway) * 4) * delta;
        flake.rotation += delta * 0.08;

        if (flake.y > viewHeight + flake.size) {
          flake.y = -flake.size;
          flake.x = Math.random() * viewWidth;
        }
        if (flake.x < -flake.size) flake.x = viewWidth + flake.size;
        if (flake.x > viewWidth + flake.size) flake.x = -flake.size;
      }

      drawFlake(flake);
    });

    if (!isStaticFrame && !reduceMotion && !document.hidden) {
      frameId = window.requestAnimationFrame(drawFrame);
    }
  }

  // Останавливает отрисовку в фоновой вкладке и возобновляет её при возврате.
  function handleVisibilityChange() {
    if (document.hidden) {
      window.cancelAnimationFrame(frameId);
      frameId = 0;
      lastTime = 0;
    } else if (!reduceMotion && !frameId) {
      frameId = window.requestAnimationFrame(drawFrame);
    }
  }

  // Пересоздаёт слой после изменения размера окна с небольшой задержкой.
  function handleResize() {
    window.clearTimeout(resizeTimer);
    resizeTimer = window.setTimeout(function () {
      window.cancelAnimationFrame(frameId);
      frameId = 0;
      lastTime = 0;
      resizeCanvas();
      if (!reduceMotion && !document.hidden) {
        frameId = window.requestAnimationFrame(drawFrame);
      }
    }, 120);
  }

  resizeCanvas();
  if (!reduceMotion && !document.hidden) {
    frameId = window.requestAnimationFrame(drawFrame);
  }
  document.addEventListener('visibilitychange', handleVisibilityChange);
  window.addEventListener('resize', handleResize, { passive: true });
})();
