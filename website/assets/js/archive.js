(() => {
  const latestContainer = document.getElementById('weeklyLatest');
  const archiveContainer = document.getElementById('weeklyArchive');
  const status = document.getElementById('weeklyStatus');
  if (!latestContainer || !archiveContainer || !status) return;

  const make = (tag, text, className) => {
    const element = document.createElement(tag);
    if (text) element.textContent = text;
    if (className) element.className = className;
    return element;
  };

  const assetUrl = path => {
    if (
      typeof path !== 'string' ||
      !path.startsWith('assets/cards/archive/') ||
      path.split('/').some(part => !part || part === '.' || part === '..')
    ) {
      throw new Error(`Manifest contains an invalid card path: ${path}`);
    }
    return new URL(
      path.split('/').map(encodeURIComponent).join('/'),
      new URL('/', window.location.href),
    ).href;
  };

  const pdfLink = edition => {
    if (!edition.pdf) return null;
    const link = make('a', 'Download LinkedIn Document (PDF)', 'weekly-pdf');
    link.href = assetUrl(edition.pdf);
    link.setAttribute('download', '');
    return link;
  };

  fetch('/data/manifest.json')
    .then(response => {
      if (!response.ok) throw new Error(`Feed request failed: ${response.status}`);
      return response.json();
    })
    .then(feed => {
      if (!feed || !Array.isArray(feed.editions)) {
        throw new Error('Manifest has no editions list.');
      }
      if (typeof feed.series !== 'string' || !feed.series.trim()) {
        throw new Error('Manifest has no series title.');
      }
      const editions = feed.editions;
      if (!editions.length) {
        status.textContent = 'The first weekly edition is coming soon.';
        return;
      }

      const profileUrl = new URL(feed.profile_url);
      if (
        profileUrl.protocol !== 'https:' ||
        profileUrl.hostname !== 'www.linkedin.com' ||
        !profileUrl.pathname.startsWith('/in/')
      ) {
        throw new Error('Feed contains an invalid LinkedIn profile URL.');
      }

      const [latest, ...past] = editions;
      const seriesTitle = feed.series;
      const latestLink = make('a', null, 'weekly-card-link');
      latestLink.href = profileUrl.href;
      latestLink.target = '_blank';
      latestLink.rel = 'noopener noreferrer';
      latestLink.setAttribute('aria-label', `Connect on LinkedIn: ${latest.question}`);
      const image = make('img');
      image.src = assetUrl(latest.image);
      image.alt = `${seriesTitle} card: ${latest.question}`;
      image.loading = 'lazy';

      const summary = make('div', null, 'weekly-summary');
      summary.append(
        make('p', `${latest.topic} · ${latest.date}`, 'eyebrow'),
        make('h3', latest.question),
        make('p', latest.answer),
      );
      latestLink.append(image, summary);
      latestContainer.replaceChildren(latestLink);
      const latestPdf = pdfLink(latest);
      if (latestPdf) latestContainer.append(latestPdf);
      status.textContent = '';

      if (!past.length) {
        archiveContainer.append(make('p', 'Past editions will appear here.'));
        return;
      }
      const list = make('ul');
      past.forEach(edition => {
        const item = make('li');
        const link = make('a', null, 'weekly-card-link weekly-archive-link');
        link.href = profileUrl.href;
        link.target = '_blank';
        link.rel = 'noopener noreferrer';
        link.setAttribute('aria-label', `Connect on LinkedIn: ${edition.question}`);
        const thumbnail = make('img');
        thumbnail.src = assetUrl(edition.image);
        thumbnail.alt = `${seriesTitle} card: ${edition.question}`;
        thumbnail.loading = 'lazy';
        const summary = make('div', null, 'weekly-archive-summary');
        summary.append(
          make('p', `${edition.date} · ${edition.topic}`, 'eyebrow'),
          make('h4', edition.question),
          make('p', edition.answer),
        );
        link.append(
          thumbnail,
          summary,
        );
        item.append(link);
        const editionPdf = pdfLink(edition);
        if (editionPdf) item.append(editionPdf);
        list.append(item);
      });
      archiveContainer.replaceChildren(list);
    })
    .catch(error => {
      status.textContent = 'Weekly cards are temporarily unavailable.';
      console.error('Could not load the weekly card archive.', error);
    });
})();
