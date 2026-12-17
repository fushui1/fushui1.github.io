const box = document.querySelector('#search')
const search = box.querySelector('input')
const groups = [...document.querySelectorAll('[data-group]')]
const normalize = s => s.toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f]/g,'')
const cards = [...document.querySelectorAll('[data-item]')].map(el =>
  [el, normalize(el.innerText + ' ' + el.dataset.item)])
function update() {
  const terms = normalize(search.value).trim().split(/\s+/)
  let total = 0
  for (const [el, copy] of cards) {
    el.hidden = !terms.every(t => copy.includes(t))
    if (!el.hidden) total++
  }
  for (const group of groups) {
    const count = group.querySelectorAll('[data-item]:not([hidden])').length
    group.hidden = !count
    group.querySelector('.count').textContent = count
  }
  document.querySelector('#empty').hidden = total > 0
  box.querySelector('output').textContent = search.value ? total + ' / ' + cards.length : ''
}
box.hidden = false
search.addEventListener('input', update)
window.addEventListener('pageshow',update)
document.querySelector('#reset').addEventListener('click',()=>{search.value='';update();search.focus()})
