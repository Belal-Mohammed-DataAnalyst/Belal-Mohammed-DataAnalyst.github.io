const $ = id => document.getElementById(id);

$('currentYear').textContent = new Date().getFullYear();

$('serviceList').innerHTML = services.map(([name, problem, result]) => `
  <article>
    <h3>${name}</h3>
    <p>${problem}</p>
    <p><b>You get:</b> ${result}</p>
  </article>
`).join('');

[...services.map(service => service[0]), 'Something else'].forEach(name => {
  $('serviceSelect').add(new Option(name));
});

function show(tool) {
  $('projectList').innerHTML = projects
    .filter(project => tool === 'All' || project.tool === tool)
    .map(project => `
      <article>
        ${project.image
          ? `<img class="shot" src="${project.image}" alt="${project.title}">`
          : '<div class="shot placeholder">Screenshot coming soon</div>'}
        <h3>${project.title}</h3>
        <p class="tool">${project.tool}</p>
        <p><b>Problem:</b> ${project.problem}</p>
        <p><b>Approach:</b> ${project.approach || 'Project details coming soon.'}</p>
        <p><b>Result:</b> ${project.result || 'Outcome details coming soon.'}</p>
        ${project.link ? `<a href="${project.link}">Read case study and source</a>` : ''}
      </article>
    `).join('');
  [...$('filters').children].forEach(button =>
    button.setAttribute('aria-pressed', button.textContent === tool)
  );
}

['All', ...new Set(projects.map(project => project.tool))].forEach(tool => {
  const button = document.createElement('button');
  button.textContent = tool;
  button.onclick = () => show(tool);
  $('filters').append(button);
});
show('All');
