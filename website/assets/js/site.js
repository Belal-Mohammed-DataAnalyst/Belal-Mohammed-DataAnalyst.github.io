const $ = id => document.getElementById(id);

const currentYear = $('currentYear');
if (currentYear) currentYear.textContent = new Date().getFullYear();

const navToggle = $('navToggle');
const navLinks = $('primaryNav');
if (navToggle && navLinks) {
  const mobileNav = window.matchMedia('(max-width: 820px)');

  const setMenuOpen = open => {
    navToggle.setAttribute('aria-expanded', String(open));
    navToggle.setAttribute('aria-label', open ? 'Close navigation menu' : 'Open navigation menu');
    navToggle.textContent = open ? 'Close menu' : 'Menu';
    navLinks.hidden = mobileNav.matches && !open;
  };

  const syncNavigation = () => {
    navToggle.hidden = !mobileNav.matches;
    setMenuOpen(mobileNav.matches && navToggle.getAttribute('aria-expanded') === 'true');
  };

  navToggle.addEventListener('click', () => {
    const expanded = navToggle.getAttribute('aria-expanded') === 'true';
    setMenuOpen(!expanded);
  });
  navLinks.addEventListener('click', event => {
    if (event.target.closest('a') && mobileNav.matches) {
      setMenuOpen(false);
    }
  });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && mobileNav.matches) {
      setMenuOpen(false);
      navToggle.focus();
    }
  });
  mobileNav.addEventListener('change', syncNavigation);
  syncNavigation();
}

const serviceList = $('serviceList');
const serviceSelect = $('serviceSelect');
if (typeof services !== 'undefined') {
  if (serviceList) {
    serviceList.innerHTML = services.map(([name, problem, result]) => `
      <article>
        <h3>${name}</h3>
        <p>${problem}</p>
        <p><b>You get:</b> ${result}</p>
      </article>
    `).join('');
  }

  if (serviceSelect) {
    [...services.map(service => service[0]), 'Something else'].forEach(name => {
      serviceSelect.add(new Option(name));
    });
  }
}

const projectList = $('projectList');
const filters = $('filters');
if (projectList && filters && typeof projects !== 'undefined') {
  const projectImageUrl = path => `/${path.split('/').map(encodeURIComponent).join('/')}`;

  function show(tool) {
    projectList.innerHTML = projects
      .filter(project => tool === 'All' || project.tool === tool)
      .map(project => `
        <article>
          ${project.image
            ? `<img class="shot" src="${projectImageUrl(project.image)}" alt="${project.title}">`
            : '<div class="shot placeholder">Screenshot coming soon</div>'}
          <h3>${project.title}</h3>
          <p class="tool">${project.tool}</p>
          <p><b>Problem:</b> ${project.problem}</p>
          <p><b>Approach:</b> ${project.approach || 'Project details coming soon.'}</p>
          <p><b>Result:</b> ${project.result || 'Outcome details coming soon.'}</p>
          ${project.link ? `<a href="${project.link}">Read case study and source</a>` : ''}
        </article>
      `).join('');
    [...filters.children].forEach(button =>
      button.setAttribute('aria-pressed', String(button.textContent === tool))
    );
  }

  ['All', ...new Set(projects.map(project => project.tool))].forEach(tool => {
    const button = document.createElement('button');
    button.type = 'button';
    button.textContent = tool;
    button.setAttribute('aria-pressed', String(tool === 'All'));
    button.addEventListener('click', () => show(tool));
    filters.append(button);
  });
  show('All');
}
