const language = /^ko(?:-|$)/i.test(navigator.language) ? 'ko' : 'en';
const tr = (english, korean) => language === 'ko' ? korean : english;

document.documentElement.lang = language;
if (language === 'ko') {
  document.querySelectorAll('[data-ko]').forEach(element => {
    element.textContent = element.dataset.ko;
  });
  for (const attribute of ['aria-label', 'placeholder', 'title', 'data-short-label']) {
    const translation = `data-ko-${attribute.replace(/^data-/, '')}`;
    document.querySelectorAll(`[${translation}]`).forEach(element => {
      element.setAttribute(attribute, element.getAttribute(translation));
    });
  }
}
