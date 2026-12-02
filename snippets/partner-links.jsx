export const PartnerLinks = () => {
  const sites = [
    "alhikmah.eu.org",
    "web.alhikmah.eu.org",
    "app.alhikmah.eu.org",
    "us.alhikmah.eu.org",
    "ar.alhikmah.eu.org",
    "blog.alhikmah.eu.org",
    "id.alhikmah.eu.org",
    "islamiaplication.alhikmah.eu.org",
    "libary.alhikmah.eu.org",
    "alhikmah.my.id",
    "www.alhikmah.my.id",
    "app.alhikmah.my.id",
    "awdev.my.id",
    "www.awdev.my.id",
    "app.awdev.my.id",
    "awdev.eu.org",
    "www.awdev.eu.org",
    "waumkm.xyz",
    "relmusic.github.io",
    "geturnet.github.io",
    "rumus-music.github.io",
    "wahyu9kdl.github.io",
    "indoinves.github.io",
    "mikrodinet.eu.org",
    "www.mikrodinet.eu.org",
  ];

  return (
    <div
      className="not-prose"
      style={{ display: "flex", flexWrap: "wrap", gap: "6px 16px", fontSize: 14, lineHeight: 1.6 }}
    >
      {sites.map((site) => (
        <a
          key={site}
          href={"https://" + site}
          target="_blank"
          rel="noopener"
          style={{ color: "inherit", textDecoration: "none", cursor: "text" }}
        >
          {site}
        </a>
      ))}
    </div>
  );
};
