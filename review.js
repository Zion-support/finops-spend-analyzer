(() => {
  const form = document.getElementById('finops-form');
  const report = document.getElementById('results');
  const money = new Intl.NumberFormat(document.documentElement.lang, {style: 'currency', currency: 'BRL'});
  const field = name => document.getElementById(name);
  const cents = name => Math.round(field(name).valueAsNumber * 100);

  function calculate() {
    if (!form.checkValidity()) return;
    const cloud = ['cloud-aws', 'cloud-azure', 'cloud-gcp', 'cloud-other'].reduce((n, key) => n + cents(key), 0);
    const ai = cents('genai-spend');
    const software = cents('saas-spend');
    const totals = [cloud, ai, software, cloud + ai + software];
    report.querySelectorAll('tbody tr').forEach((row, i) => {
      row.cells[1].textContent = money.format(totals[i] / 100);
      row.cells[2].textContent = money.format(totals[i] * 12 / 100);
    });
    field('context').textContent = field('company').value.trim();
    const checks = [
      cloud > 0 && field('idle-suspected').value !== 'no',
      cloud > 0 && field('servers').valueAsNumber > 0,
      field('environments').valueAsNumber >= 3,
      cloud + ai > 0 && field('untagged').value !== 'no',
      ai > 0,
      cloud > 0 && field('commitments').value !== 'most',
      software > 0
    ];
    report.querySelectorAll('li').forEach((li, i) => { li.hidden = !checks[i]; });
    field('empty').hidden = checks.some(Boolean);
    report.hidden = false;
  }
  form.addEventListener('submit', event => {
    event.preventDefault();
    calculate();
    report.focus();
  });
  form.addEventListener('input', () => { report.hidden = true; });
  form.addEventListener('reset', () => {
    report.hidden = true;
    requestAnimationFrame(calculate);
  });
  field('print').addEventListener('click', () => window.print());
  form.hidden = false;
  calculate();
})();
