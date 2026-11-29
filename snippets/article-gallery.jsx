// FASTSONG article gallery
export const ArticleGallery = ({ title, count = 4 }) => {
  const images = [
    "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEidX6pKPxxxhy1Ipg7C8OcTF6tbrdCnyzdVxRnVDt8bfCsaxDzc3U0wC-rZlozUaG7BcHJ5T6MRgAMYNAnLkAWTIPPipjJpddzboT9sB5OfojCBSQ3QZlF8ag9RsxaJL__b5VvuAtf0le93geBFJ8BdQFtcoV_0dNN2EeJNoc-wAbRHV4jPieRNdVlqlFc/w640/images%20(10).jpeg",
    "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEhAA2GAWvtOd0lgqyxIpf2JuxcWnl0wljoHAbRXhGcJ1Hj_7DSGxef2MytDZ7ao934IkyzDBQ6wqO_MkJz2lZ5nBKHXFeu0sbuTHz_XgpwWqek_0AIdlFsfC4OMfZciJK8TOJo5lXixrkTNGmncfcAwMrDI88bKv7MxAT_PwNLTfJ_XIPpSGXYfk-vl9Bg/w640/images%20(12).jpeg",
    "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEibfg9f7uJyWmnlCPytYEoA8GApUy5gO9qj6Us5p2Y1SDsNPKsqrOj8t7hUPTkgCOQPrnro6rTYVsUIjZti7UpoAMmEnNEWqcZG07VXW3ikkd6F1J7K1HvikqKJHoMlCa6j-DhnrR0tLRtad0zERaa0RpxVlFIEJlmCsbfouRJsOxlq41b60v4Z4mSYVEI/w640/alexander-shatov-JlO3-oY5ZlQ-unsplash-scaled.jpg",
    "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEgVsZVU3OyiUaib3JyzcCirBvwz4ZyfjrTr8QpfkHzhZlXoJoD88Mq2JORSVxhTBQjxqGAN1o7-6fJqouZB25bSnhAQ_OefRzCG_Aua68VCrL_nMncOXXfinGIL4_S1d8CQE1VChjfeZiey-rAwSWdcLRGfSvtbvsTssyFHm6Zo49It80EhJZARYaLiljI/w640/ios-27-apple-music-what-features-changes-do-we-need-v0-l50d0n62vd1h1.jpeg",
    "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEi1NEwqb-pGhhQwHM4WWQMVsiHlKY8AiJQsCLJADcK1o3ei76V7FxuTNtU_P5-dkzKu-ClNuXCbVSTOE1YBwdv7fjbL8uLwe9X7d9dDTqn-utfmq7OqZwCeURoOS2IVIwlAj19NNlf2PLKw07ejw8f8q_lEYgu2Eg-i3Iyoq2D72oxPb62qjrjymHuFNRM/w640/00ek4AmCarzfLmhUlZvWvxj-29..v1693940445.png",
    "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEicl2ba1s0sK9OEcE26I1CGGrj8dKhsUdmfmVjfU9ihShQT15ZGXjWelBBU4JHdDO3_E2_jCnsiIsnxKOCMdrbdvS_FLU3w5pm8SWRmZ43K3jpEyqCgsvCfceFqFhVLnR-vNgooixkoi4kQeJlPhW7mLhOaWdXt_T1xByYBxR3nlojz7MMFifOUj3Bhdl8/w640/1900x1900-000000-80-0-0.jpg",
    "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEjq481kOME6-96vzbeb2V0faj56clSvIgTDSARKbCzbfk55s2UsXI-fYb46ALxj5g6W99EkJgVW61csG5iQGUR9NS5PpWtecPftB_u_9-P_CEqvICV6w7B3JvFxXz9iZOzV1k78WkOayTAR2Mfp2tFm52fKvn5E6eBiSznHVlB4RNnuZGJW1d59lRH52QI/w640/images%20(9).jpeg",
  ];
  let seed = 0;
  for (let i = 0; i < title.length; i++) seed = (seed * 31 + title.charCodeAt(i)) % 997;
  const n = Math.max(3, Math.min(5, count));
  const picked = [];
  for (let i = 0; i < n; i++) picked.push(images[(seed + i * 2) % images.length]);
  return (
    <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(180px, 1fr))", gap: "12px", margin: "24px 0" }}>
      {picked.map((src, i) => (
        <img
          key={i}
          src={src}
          alt={i === 0 ? title : title + " " + (i + 1)}
          title={title}
          loading="lazy"
          style={{ width: "100%", aspectRatio: "4 / 3", objectFit: "cover", borderRadius: "12px", margin: 0 }}
        />
      ))}
    </div>
  );
};
