// Run with node check.js > reference.csv
let state = 20261215
function random() {
  state ^= state << 13
  state ^= state >>> 17
  state ^= state << 5
  return (state >>> 0) / 4294967296
}
const avg = a => a.reduce((x, y) => x + y) / a.length

function profile(d, cv) {
  while (true) {
    const a = Array.from({length: d}, random)
    const m = avg(a)
    const sd = Math.sqrt(avg(a.map(v => (v - m) ** 2)))
    const q = a.map(v => 1 + cv * (v - m) / sd)
    if (q.every(v => v > 0 && v < 2.5)) return q
  }
}

function exact(p) {
  const d = p.length
  const mass = [1], count = [1]
  for (const r of p) {
    const n = mass.length
    for (let i = 0; i < n; i++) {
      mass[i + n] = mass[i] * r
      mass[i] *= 1 - r
    }
    // How often do we get k flips, regardless of which qubits flipped?
    count.push(0)
    for (let k = count.length - 1; k >= 0; k--)
      count[k] = count[k] * (1 - r) + (count[k - 1] || 0) * r
  }
  let majority = 0, aware = 0
  for (let i = 0; i < mass.length / 2; i++) {
    const a = mass[i], b = mass[mass.length - 1 - i]
    const flips = i.toString(2).split('1').length - 1
    majority += flips > d / 2 ? a : b
    aware += Math.min(a, b)
  }
  const tail = count.slice((d + 1) / 2).reduce((a, b) => a + b)
  if (Math.abs(tail - majority) > 1e-11 * majority || aware > majority * (1 + 1e-12))
    throw Error('Check the decoder')
  return [majority, aware]
}

console.log('d,cv,mean,majority,aware,reduction,improved,se')
for (const d of [3, 5, 7, 9, 11]) {
  for (const cv of [0, .25, .5, .75, .9]) {
    const profiles = Array.from({length: cv ? 300 : 1}, () => profile(d, cv))
    for (const mean of [.01, .05, .1, .12, .15, .2]) {
      const pairs = profiles.map(q => exact(q.map(v => v * mean)))
      const x = avg(pairs.map(r => r[0])), y = avg(pairs.map(r => r[1]))
      const improved = pairs.filter(([a,b]) => 1 - b/a > 1e-10).length
      if (!cv && Math.abs(y/x - 1) > 1e-11) throw Error('Uniform check')
      const se = cv ? Math.sqrt(avg(pairs.map(([a,b]) => (b - y/x*a)**2))/299)/x : 0
      console.log([d, cv, mean, x, y, 1 - y/x, improved, se].join(','))
    }
  }
}
