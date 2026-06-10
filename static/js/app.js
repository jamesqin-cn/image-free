let isGenerating = false;
let selectedRatio = '1:1';
let selectedSize = null;

// 预定义比例 -> 像素映射
const RATIO_TO_SIZE = {
  '1:1': {w: 1024, h: 1024},
  '3:4': {w: 768, h: 1024},
  '4:3': {w: 1024, h: 768},
  '9:16': {w: 576, h: 1024},
  '16:9': {w: 1024, h: 576},
};

// 增强提示词
const enhanceBtn = document.getElementById('enhance-btn');
const ENHANCE_SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m12 3-1.912 5.813a2 2 0 0 1-1.275 1.275L3 12l5.813 1.912a2 2 0 0 1 1.275 1.275L12 21l1.912-5.813a2 2 0 0 1 1.275 1.275L21 12l-5.813-1.912a2 2 0 0 1-1.275-1.275L12 3Z"/><path d="M5 3v4"/><path d="M19 17v4"/><path d="M3 5h4"/><path d="M17 19h4"/></svg>';

enhanceBtn.addEventListener('click', async () => {
  const prompt = document.getElementById('prompt').value.trim();
  if (!prompt) {
    showStatus('请先输入提示词', 'error');
    return;
  }
  enhanceBtn.disabled = true;
  const spinner = '<span class="spinner" style="width:16px;height:16px;"></span>';
  enhanceBtn.querySelector('svg').outerHTML = spinner;

  try {
    const resp = await fetch('/api/enhance-prompt', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({prompt}),
    });
    const data = await resp.json();
    if (data.code === 0 && data.data?.prompt) {
      document.getElementById('prompt').value = data.data.prompt;
      showStatus('提示词已增强', 'success');
    } else {
      showStatus(data.message || '增强失败', 'error');
    }
  } catch (err) {
    showStatus('网络错误：' + err.message, 'error');
  } finally {
    enhanceBtn.querySelector('.spinner').outerHTML = ENHANCE_SVG;
    enhanceBtn.disabled = false;
  }
});

// 切换比例按钮时，同步自定义输入框
document.querySelectorAll('.ratio-btn').forEach((btn) => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.ratio-btn').forEach((b) => b.classList.remove('active'));
    btn.classList.add('active');
    selectedRatio = btn.dataset.ratio;
    selectedSize = null;

    // 同步自定义输入框
    const size = RATIO_TO_SIZE[selectedRatio];
    const cw = document.getElementById('custom-width');
    const ch = document.getElementById('custom-height');
    cw.value = size.w;
    ch.value = size.h;
  });
});

// 自定义输入框
const cwInput = document.getElementById('custom-width');
const chInput = document.getElementById('custom-height');

function onCustomSizeChange() {
  const w = parseInt(cwInput.value);
  const h = parseInt(chInput.value);
  if (w > 0 && h > 0 && w <= 2048 && h <= 2048) {
    selectedSize = {w, h};
    // 禁用比例按钮
    document.querySelectorAll('.ratio-btn').forEach((b) => b.classList.remove('active'));
  }
}

cwInput.addEventListener('input', onCustomSizeChange);
chInput.addEventListener('input', onCustomSizeChange);

document.getElementById('generate-btn').addEventListener('click', startGeneration);
document.getElementById('new-image-btn').addEventListener('click', startGeneration);

async function startGeneration() {
  if (isGenerating) return;

  const prompt = document.getElementById('prompt').value.trim();
  if (!prompt) {
    showStatus('请输入图片描述', 'error');
    return;
  }

  isGenerating = true;
  const btn = document.getElementById('generate-btn');
  btn.disabled = true;
  btn.innerHTML = '<span class="spinner"></span><span class="btn-text">生成中...</span>';
  showStatus('正在创建图片，请稍候...', 'success');

  try {
    const payload = {
      prompt: prompt,
      aspect_ratio: selectedRatio,
    };
    if (selectedSize) {
      payload.size = `${selectedSize.w}x${selectedSize.h}`;
    }

    const resp = await fetch('/api/image', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify(payload),
    });
    const data = await resp.json();
    if (data.code !== 0 || !data.data?.task_id) {
      showStatus('创建任务失败', 'error');
      btn.disabled = false;
      btn.innerHTML = '<span class="btn-icon">✦</span><span class="btn-text">生成图片</span>';
      isGenerating = false;
      return;
    }
    pollTask(data.data.task_id);
  } catch (err) {
    showStatus('网络错误：' + err.message, 'error');
    btn.disabled = false;
    btn.innerHTML = '<span class="btn-icon">✦</span><span class="btn-text">生成图片</span>';
    isGenerating = false;
  }
}

async function pollTask(taskId) {
  const poll = async () => {
    try {
      const resp = await fetch(`/api/task/${taskId}`);
      const data = await resp.json();

      if (data.code === 0 && data.data?.status === 'completed') {
        clearResult();
        showResult(data.data.image_url);
        resetBtn();
        isGenerating = false;
      } else if (data.data?.status === 'failed') {
        showStatus(data.data.error || '生成失败', 'error');
        resetBtn();
        isGenerating = false;
      } else {
        // Still processing
        setTimeout(poll, 3000);
      }
    } catch (err) {
      console.error('Poll error:', err);
      setTimeout(poll, 3000);
    }
  };
  setTimeout(poll, 3000);
}

function clearResult() {
  document.getElementById('result-content').style.display = 'none';
  document.getElementById('result-image').src = '';
  document.getElementById('result-placeholder').style.display = 'block';
  document.getElementById('gen-status').className = 'status-msg';
}

function showResult(url) {
  document.getElementById('result-placeholder').style.display = 'none';
  document.getElementById('result-content').style.display = 'flex';
  const img = document.getElementById('result-image');
  img.onload = function() {
    document.getElementById('gen-status').className = 'status-msg';
  };
  img.src = url;
  const dl = document.getElementById('download-link');
  dl.href = url;
  if (!url.startsWith('data:')) {
    dl.download = url.split('/').pop().split('?')[0] || 'image.png';
  }
  showStatus('图片生成完成！', 'success');
}

function showStatus(msg, type) {
  const el = document.getElementById('gen-status');
  el.textContent = msg;
  el.className = 'status-msg show ' + type;
  if (type === 'success' && !msg.includes('完成')) {
    setTimeout(() => { el.className = 'status-msg'; }, 3000);
  }
}

function resetBtn() {
  const btn = document.getElementById('generate-btn');
  btn.disabled = false;
  btn.innerHTML = '<span class="btn-icon">✦</span><span class="btn-text">生成图片</span>';
}
