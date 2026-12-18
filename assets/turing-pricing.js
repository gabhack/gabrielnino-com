/**
 * TuringPricing — Conversión Automática de Precios por Ubicación + TRM Oficial del Día
 * Fuente primaria: https://turingagentes.com/api/fx (Superintendencia Financiera de Colombia + FX diario)
 * Respaldo directo en navegador: datos.gov.co (SFC) + open.er-api.com + geojs.io
 *
 * Uso declarativo en cualquier HTML:
 *   <span data-price-usd="29" data-price-suffix="/mes">$29 USD/mes</span>
 *   <span data-price-usd="39" data-price-usd-max="99">$39–$99 USD</span>
 *   <span data-price-ref-usd="29" data-price-suffix="/mes"></span>
 *   <div data-trm-badge data-trm-switcher="true"></div>
 */
(function (global) {
  "use strict";

  const FX_CACHE_KEY = "turing_fx_snapshot_v1";
  const COUNTRY_CACHE_KEY = "turing_pricing_country_v1";
  const CACHE_TTL_MS = 2 * 60 * 60 * 1000;

  const FALLBACK_RATES = {
    USD: 1,
    COP: 3459.43,
    MXN: 19.91,
    ARS: 1617.68,
    CLP: 1014.66,
    PEN: 3.47,
    BRL: 5.73,
    EUR: 0.9334,
    GBP: 0.7825,
    CAD: 1.4437,
    AUD: 1.59,
    CHF: 0.89,
    UYU: 41.67,
    CRC: 441.52,
    DOP: 61.57,
    GTQ: 7.64,
    PYG: 7800,
    BOB: 6.91,
    HNL: 25.3,
    NIO: 36.8,
  };

  const CURRENCY_META = {
    USD: { code: "USD", symbol: "$", locale: "en-US" },
    COP: { code: "COP", symbol: "$", locale: "es-CO" },
    MXN: { code: "MXN", symbol: "$", locale: "es-MX" },
    ARS: { code: "ARS", symbol: "$", locale: "es-AR" },
    CLP: { code: "CLP", symbol: "$", locale: "es-CL" },
    PEN: { code: "PEN", symbol: "S/", locale: "es-PE" },
    BRL: { code: "BRL", symbol: "R$", locale: "pt-BR" },
    EUR: { code: "EUR", symbol: "€", locale: "es-ES" },
    GBP: { code: "GBP", symbol: "£", locale: "en-GB" },
    CAD: { code: "CAD", symbol: "CA$", locale: "en-CA" },
    AUD: { code: "AUD", symbol: "A$", locale: "en-AU" },
    CHF: { code: "CHF", symbol: "CHF ", locale: "de-CH" },
    UYU: { code: "UYU", symbol: "$U", locale: "es-UY" },
    CRC: { code: "CRC", symbol: "₡", locale: "es-CR" },
    DOP: { code: "DOP", symbol: "RD$", locale: "es-DO" },
    GTQ: { code: "GTQ", symbol: "Q", locale: "es-GT" },
    PYG: { code: "PYG", symbol: "₲", locale: "es-PY" },
    BOB: { code: "BOB", symbol: "Bs", locale: "es-BO" },
    HNL: { code: "HNL", symbol: "L", locale: "es-HN" },
    NIO: { code: "NIO", symbol: "C$", locale: "es-NI" },
  };

  const COUNTRY_TO_CURRENCY = {
    CO: "COP", MX: "MXN", AR: "ARS", CL: "CLP", PE: "PEN", BR: "BRL",
    UY: "UYU", CR: "CRC", DO: "DOP", GT: "GTQ", PY: "PYG", BO: "BOB",
    HN: "HNL", NI: "NIO", GB: "GBP", UK: "GBP", CA: "CAD", AU: "AUD",
    CH: "CHF", US: "USD", EC: "USD", PA: "USD", SV: "USD", PR: "USD", VE: "USD",
    ES: "EUR", DE: "EUR", FR: "EUR", IT: "EUR", PT: "EUR", NL: "EUR",
    BE: "EUR", AT: "EUR", IE: "EUR", FI: "EUR", GR: "EUR", SK: "EUR",
    SI: "EUR", EE: "EUR", LV: "EUR", LT: "EUR", LU: "EUR", MT: "EUR",
    CY: "EUR", HR: "EUR",
  };

  const COUNTRY_INFO = {
    CO: { flag: "🇨🇴", nameEs: "Colombia", nameEn: "Colombia" },
    MX: { flag: "🇲🇽", nameEs: "México", nameEn: "Mexico" },
    AR: { flag: "🇦🇷", nameEs: "Argentina", nameEn: "Argentina" },
    CL: { flag: "🇨🇱", nameEs: "Chile", nameEn: "Chile" },
    PE: { flag: "🇵🇪", nameEs: "Perú", nameEn: "Peru" },
    BR: { flag: "🇧🇷", nameEs: "Brasil", nameEn: "Brazil" },
    EC: { flag: "🇪🇨", nameEs: "Ecuador", nameEn: "Ecuador" },
    PA: { flag: "🇵🇦", nameEs: "Panamá", nameEn: "Panama" },
    UY: { flag: "🇺🇾", nameEs: "Uruguay", nameEn: "Uruguay" },
    CR: { flag: "🇨🇷", nameEs: "Costa Rica", nameEn: "Costa Rica" },
    DO: { flag: "🇩🇴", nameEs: "Rep. Dominicana", nameEn: "Dominican Rep." },
    GT: { flag: "🇬🇹", nameEs: "Guatemala", nameEn: "Guatemala" },
    ES: { flag: "🇪🇸", nameEs: "España", nameEn: "Spain" },
    US: { flag: "🇺🇸", nameEs: "Estados Unidos", nameEn: "United States" },
    GB: { flag: "🇬🇧", nameEs: "Reino Unido", nameEn: "United Kingdom" },
    CA: { flag: "🇨🇦", nameEs: "Canadá", nameEn: "Canada" },
    DE: { flag: "🇩🇪", nameEs: "Alemania", nameEn: "Germany" },
    FR: { flag: "🇫🇷", nameEs: "Francia", nameEn: "France" },
  };

  const SWITCHER_OPTIONS = [
    ["CO", "🇨🇴 Colombia (COP)"],
    ["MX", "🇲🇽 México (MXN)"],
    ["US", "🇺🇸 USA / Global (USD)"],
    ["CL", "🇨🇱 Chile (CLP)"],
    ["PE", "🇵🇪 Perú (PEN)"],
    ["AR", "🇦🇷 Argentina (ARS)"],
    ["ES", "🇪🇸 Europa (EUR)"],
    ["BR", "🇧🇷 Brasil (BRL)"],
    ["GB", "🇬🇧 UK (GBP)"],
    ["CA", "🇨🇦 Canadá (CAD)"],
    ["CR", "🇨🇷 Costa Rica (CRC)"],
    ["DO", "🇩🇴 Rep. Dom. (DOP)"],
    ["UY", "🇺🇾 Uruguay (UYU)"],
    ["GT", "🇬🇹 Guatemala (GTQ)"],
  ];

  function safeGet(k) {
    try { return global.localStorage?.getItem(k) || ""; } catch { return ""; }
  }
  function safeSet(k, v) {
    try { global.localStorage?.setItem(k, v); } catch {}
  }

  function getBogotaDateStr() {
    try {
      return new Intl.DateTimeFormat("en-CA", {
        timeZone: "America/Bogota",
        year: "numeric",
        month: "2-digit",
        day: "2-digit",
      }).format(new Date());
    } catch {
      return new Date().toISOString().slice(0, 10);
    }
  }

  function formatShortDate(isoDate, lang) {
    if (!isoDate || !/^\d{4}-\d{2}-\d{2}/.test(isoDate)) return "";
    try {
      const [y, m, d] = isoDate.slice(0, 10).split("-").map(Number);
      const dt = new Date(Date.UTC(y, m - 1, d, 12, 0, 0));
      return dt.toLocaleDateString(lang === "en" ? "en-US" : "es-CO", {
        day: "numeric",
        month: "short",
        year: "numeric",
        timeZone: "UTC",
      });
    } catch {
      return isoDate.slice(0, 10);
    }
  }

  function detectCountryFromBrowser() {
    // 1. Query string override (?pais=MX, ?country=CL, ?currency=EUR)
    try {
      const qp = new URLSearchParams(global.location?.search || "");
      const qCountry = (qp.get("pais") || qp.get("country") || "").trim().toUpperCase();
      if (qCountry === "EN") return { country: "US", explicit: true };
      if (qCountry && (COUNTRY_TO_CURRENCY[qCountry] || qCountry.length === 2)) {
        return { country: qCountry, explicit: true };
      }
      const qCur = (qp.get("currency") || qp.get("moneda") || "").trim().toUpperCase();
      if (qCur && CURRENCY_META[qCur]) {
        const matchCountry = Object.keys(COUNTRY_TO_CURRENCY).find((c) => COUNTRY_TO_CURRENCY[c] === qCur) || "US";
        return { country: matchCountry, explicit: true };
      }
    } catch {}

    // 2. Manual selection persisted
    const saved = safeGet(COUNTRY_CACHE_KEY).trim().toUpperCase();
    if (saved && saved.length === 2) return { country: saved, explicit: true };

    // 3. Timezone hint (zero latency before IP fetch returns)
    try {
      const tz = Intl.DateTimeFormat().resolvedOptions().timeZone || "";
      if (/Bogota/i.test(tz)) return { country: "CO", explicit: false };
      if (/Mexico|Monterrey|Tijuana|Cancun|Chihuahua|Merida|Mazatlan/i.test(tz)) return { country: "MX", explicit: false };
      if (/Argentina|Buenos_Aires|Cordoba|Mendoza/i.test(tz)) return { country: "AR", explicit: false };
      if (/Santiago/i.test(tz)) return { country: "CL", explicit: false };
      if (/Lima/i.test(tz)) return { country: "PE", explicit: false };
      if (/Sao_Paulo|Fortaleza|Recife|Bahia|Manaus/i.test(tz)) return { country: "BR", explicit: false };
      if (/Montevideo/i.test(tz)) return { country: "UY", explicit: false };
      if (/Costa_Rica/i.test(tz)) return { country: "CR", explicit: false };
      if (/Santo_Domingo/i.test(tz)) return { country: "DO", explicit: false };
      if (/Guatemala/i.test(tz)) return { country: "GT", explicit: false };
      if (/Guayaquil/i.test(tz)) return { country: "EC", explicit: false };
      if (/Panama/i.test(tz)) return { country: "PA", explicit: false };
      if (/Madrid|Canary/i.test(tz)) return { country: "ES", explicit: false };
      if (/London/i.test(tz)) return { country: "GB", explicit: false };
      if (/Toronto|Vancouver|Montreal|Edmonton/i.test(tz)) return { country: "CA", explicit: false };
      if (/Paris/i.test(tz)) return { country: "FR", explicit: false };
      if (/Berlin/i.test(tz)) return { country: "DE", explicit: false };
      if (/Rome/i.test(tz)) return { country: "IT", explicit: false };
      if (/Lisbon/i.test(tz)) return { country: "PT", explicit: false };
      if (/New_York|Chicago|Denver|Los_Angeles|Phoenix/i.test(tz)) return { country: "US", explicit: false };
    } catch {}

    // 4. navigator.language region
    const navLang = (global.navigator?.language || "").toUpperCase();
    const parts = navLang.split(/[-_]/);
    if (parts[1] && COUNTRY_TO_CURRENCY[parts[1]]) {
      return { country: parts[1], explicit: false };
    }
    if (navLang.startsWith("EN")) return { country: "US", explicit: false };
    return { country: "CO", explicit: false };
  }

  function resolveCurrency(countryOrCurrency) {
    const k = String(countryOrCurrency || "US").trim().toUpperCase();
    if (CURRENCY_META[k]) return k;
    return COUNTRY_TO_CURRENCY[k] || "USD";
  }

  function roundLocalAmount(rawAmount, currencyCode, baseUsd) {
    const raw = Number(rawAmount);
    if (!Number.isFinite(raw) || raw <= 0) return 0;
    const cur = String(currencyCode || "USD").toUpperCase();
    if (cur === "USD") {
      const hasCents = baseUsd !== undefined && baseUsd !== null
        ? !Number.isInteger(Number(baseUsd))
        : !Number.isInteger(raw);
      return hasCents ? Math.round(raw * 100) / 100 : Math.round(raw);
    }
    if (cur === "COP") {
      if (raw >= 20000) return Math.round(raw / 1000) * 1000;
      return Math.max(100, Math.round(raw / 100) * 100);
    }
    if (cur === "CLP" || cur === "PYG" || cur === "ARS" || cur === "CRC") {
      if (raw >= 100000) return Math.round(raw / 1000) * 1000;
      if (raw >= 10000) return Math.round(raw / 500) * 500;
      if (raw >= 1000) return Math.round(raw / 100) * 100;
      return Math.round(raw / 10) * 10;
    }
    if (cur === "MXN" || cur === "UYU" || cur === "DOP" || cur === "HNL" || cur === "NIO") {
      if (raw >= 500) return Math.round(raw / 10) * 10;
      if (raw >= 50) return Math.round(raw);
      return Math.round(raw * 100) / 100;
    }
    const wantsDecimals = (baseUsd !== undefined && baseUsd !== null && !Number.isInteger(Number(baseUsd))) || raw < 20;
    return wantsDecimals ? Math.round(raw * 100) / 100 : Math.round(raw);
  }

  function formatMoney(amount, currencyCode, opts) {
    const o = opts || {};
    const cur = String(currencyCode || "USD").toUpperCase();
    const meta = CURRENCY_META[cur] || CURRENCY_META.USD;
    const n = Number(amount) || 0;
    const hasDec = !Number.isInteger(n) && Math.abs(n - Math.round(n)) > 0.001;
    const decimals = o.decimals !== undefined ? o.decimals : (hasDec ? 2 : 0);
    const numStr = n.toLocaleString(meta.locale, {
      minimumFractionDigits: decimals,
      maximumFractionDigits: decimals,
    });
    const symSpace = (meta.symbol === "S/" || meta.symbol === "R$" || meta.symbol === "Bs" || meta.symbol === "Q" || meta.symbol === "L") ? " " : "";
    const core = `${meta.symbol}${symSpace}${numStr}${o.plus ? "+" : ""}`;
    if (o.includeCode === false) return core;
    if ((cur === "EUR" || cur === "GBP") && !o.forceCode) return core;
    return `${core} ${cur}`;
  }

  function formatCompact(amount, currencyCode, opts) {
    const o = opts || {};
    const cur = String(currencyCode || "USD").toUpperCase();
    const meta = CURRENCY_META[cur] || CURRENCY_META.USD;
    const n = Number(amount) || 0;
    if ((cur === "COP" || cur === "CLP" || cur === "ARS" || cur === "PYG" || cur === "CRC") && n >= 1000 && n < 1000000) {
      return `${meta.symbol}${Math.round(n / 1000)}k${o.plus ? "+" : ""} ${cur}`;
    }
    return formatMoney(n, cur, o);
  }

  function loadCachedSnapshot() {
    try {
      const raw = safeGet(FX_CACHE_KEY);
      if (!raw) return null;
      const parsed = JSON.parse(raw);
      if (parsed && Number(parsed.trmCop) > 1500 && parsed.rates) {
        return parsed;
      }
    } catch {}
    return null;
  }

  const initialGuess = detectCountryFromBrowser();
  const cachedSnap = loadCachedSnapshot();
  const todayStr = getBogotaDateStr();

  const state = {
    country: initialGuess.country,
    explicitCountry: initialGuess.explicit,
    currency: resolveCurrency(initialGuess.country),
    trmCop: Number(cachedSnap?.trmCop) || FALLBACK_RATES.COP,
    trmDate: cachedSnap?.trmDate || todayStr,
    trmSource: cachedSnap?.trmSource || "Superintendencia Financiera de Colombia (TRM oficial)",
    fxDate: cachedSnap?.fxDate || todayStr,
    rates: Object.assign({}, FALLBACK_RATES, cachedSnap?.rates || {}),
    fetchedAtMs: Number(cachedSnap?.fetchedAtMs) || 0,
    ready: false,
    ipDetectedCountry: cachedSnap?.ipDetectedCountry || "",
  };

  const listeners = new Set();
  let initPromise = null;

  function emitChange() {
    hydrate(document);
    listeners.forEach((fn) => {
      try { fn(getState()); } catch {}
    });
    try {
      global.dispatchEvent(new CustomEvent("turing:fx-change", { detail: getState() }));
    } catch {}
  }

  function getLang() {
    const htmlLang = (document.documentElement?.lang || "").toLowerCase();
    return htmlLang.startsWith("en") ? "en" : "es";
  }

  function getRate(currencyCode) {
    const cur = resolveCurrency(currencyCode || state.country);
    if (cur === "COP") return Number(state.trmCop) || Number(state.rates.COP) || FALLBACK_RATES.COP;
    return Number(state.rates[cur]) || FALLBACK_RATES[cur] || 1;
  }

  function convert(amountUsd, countryOrCurrency) {
    const usd = Number(amountUsd) || 0;
    const target = countryOrCurrency || state.country;
    const currency = resolveCurrency(target);
    const meta = CURRENCY_META[currency] || CURRENCY_META.USD;
    const rate = getRate(currency);
    const amount = roundLocalAmount(usd * rate, currency, usd);
    return {
      country: state.country,
      currency,
      symbol: meta.symbol,
      locale: meta.locale,
      rate,
      amountUsd: usd,
      amount,
      isUsd: currency === "USD",
      formatted: formatMoney(amount, currency),
      formattedNoCode: formatMoney(amount, currency, { includeCode: false }),
      formattedCompact: formatCompact(amount, currency),
      usdFormatted: formatMoney(usd, "USD"),
      trmCop: state.trmCop,
      trmDate: state.trmDate,
    };
  }

  function format(amountUsd, opts) {
    const o = opts || {};
    const c = convert(amountUsd, o.country || o.currency);
    const base = o.mode === "compact"
      ? formatCompact(c.amount, c.currency, { plus: o.plus })
      : formatMoney(c.amount, c.currency, { includeCode: o.mode !== "nocode", plus: o.plus, forceCode: o.forceCode });
    const suffix = o.suffix || "";
    const prefix = o.prefix || "";
    if (o.mode === "inline-ref" && !c.isUsd) {
      return `${prefix}${base}${suffix} (${c.usdFormatted}${suffix})`;
    }
    return `${prefix}${base}${suffix}`;
  }

  function formatRange(usdMin, usdMax, opts) {
    const o = opts || {};
    const c1 = convert(usdMin, o.country || o.currency);
    const c2 = convert(usdMax, o.country || o.currency);
    const p1 = formatMoney(c1.amount, c1.currency, { includeCode: false });
    const p2 = formatMoney(c2.amount, c2.currency, { includeCode: o.mode !== "nocode", plus: o.plus });
    const suffix = o.suffix || "";
    const prefix = o.prefix || "";
    return `${prefix}${p1}–${p2}${suffix}`;
  }

  function getCountryMeta(countryCode) {
    const cc = String(countryCode || state.country || "US").toUpperCase();
    const info = COUNTRY_INFO[cc];
    return info ? Object.assign({ code: cc }, info) : { code: cc, flag: "🌎", nameEs: cc, nameEn: cc };
  }

  function formatRateNotice(lang) {
    const l = lang || getLang();
    const cur = state.currency;
    const cm = getCountryMeta(state.country);
    const dateLabel = formatShortDate(state.trmDate || state.fxDate, l);
    if (cur === "COP") {
      const trmFmt = Number(state.trmCop).toLocaleString("es-CO", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
      return l === "en"
        ? `${cm.flag} Colombia · Prices in COP · Official TRM (${dateLabel}): $${trmFmt} COP/USD`
        : `${cm.flag} Colombia · Precios en COP · TRM oficial hoy (${dateLabel}): $${trmFmt} COP/USD`;
    }
    if (cur === "USD") {
      return l === "en"
        ? `${cm.flag} ${cm.nameEn} · Prices in USD · Transparent global pricing`
        : `${cm.flag} ${cm.nameEs} · Precios en USD · Tarifa directa sin recargos`;
    }
    const rate = getRate(cur);
    const meta = CURRENCY_META[cur] || CURRENCY_META.USD;
    const rateFmt = rate.toLocaleString(meta.locale, {
      minimumFractionDigits: rate >= 100 ? 0 : 2,
      maximumFractionDigits: rate >= 100 ? 2 : 4,
    });
    return l === "en"
      ? `${cm.flag} ${cm.nameEn} · Prices in ${cur} · Daily rate (${dateLabel}): 1 USD = ${rateFmt} ${cur}`
      : `${cm.flag} ${cm.nameEs} · Precios en ${cur} · Tasa hoy (${dateLabel}): 1 USD = ${rateFmt} ${cur}`;
  }

  function formatSubReference(amountUsd, opts) {
    const o = opts || {};
    const l = o.lang || getLang();
    const c = convert(amountUsd, o.country || o.currency);
    const suffix = o.suffix || "";
    if (c.isUsd) {
      return o.usdFallbackText !== undefined
        ? o.usdFallbackText
        : (l === "en" ? "Transparent USD billing · Zero hidden fees" : "Precio directo en USD · Sin costos ocultos");
    }
    if (c.currency === "COP") {
      const trmFmt = Number(state.trmCop).toLocaleString("es-CO", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
      return l === "en"
        ? `Ref. ${c.usdFormatted}${suffix} · Official TRM today: $${trmFmt} COP`
        : `Equivale a ${c.usdFormatted}${suffix} · TRM oficial hoy: $${trmFmt} COP`;
    }
    const rateFmt = c.rate.toLocaleString(c.locale, {
      minimumFractionDigits: c.rate >= 100 ? 0 : 2,
      maximumFractionDigits: c.rate >= 100 ? 2 : 2,
    });
    return l === "en"
      ? `Ref. ${c.usdFormatted}${suffix} · Today's rate: 1 USD = ${rateFmt} ${c.currency}`
      : `Ref. ${c.usdFormatted}${suffix} · Tasa hoy: 1 USD = ${rateFmt} ${c.currency}`;
  }

  function getState() {
    const cm = getCountryMeta(state.country);
    return {
      country: state.country,
      countryFlag: cm.flag,
      countryNameEs: cm.nameEs,
      countryNameEn: cm.nameEn,
      currency: state.currency,
      rate: getRate(state.currency),
      trmCop: state.trmCop,
      trmDate: state.trmDate,
      trmSource: state.trmSource,
      fxDate: state.fxDate,
      rates: Object.assign({}, state.rates),
      ready: state.ready,
    };
  }

  function setCountry(countryCode, persist) {
    const cc = String(countryCode || "").trim().toUpperCase();
    if (!cc) return;
    const normalized = cc === "EN" ? "US" : cc;
    state.country = normalized;
    state.currency = resolveCurrency(normalized);
    if (persist !== false) {
      state.explicitCountry = true;
      safeSet(COUNTRY_CACHE_KEY, normalized);
    }
    emitChange();
  }

  function hydrate(root) {
    const scope = root || document;
    if (!scope || !scope.querySelectorAll) return;
    const lang = getLang();

    scope.querySelectorAll("[data-price-usd]").forEach((el) => {
      const usd = Number(el.getAttribute("data-price-usd"));
      if (!Number.isFinite(usd)) return;
      const usdMaxAttr = el.getAttribute("data-price-usd-max");
      const mode = el.getAttribute("data-price-mode") || "full";
      const plus = el.getAttribute("data-price-plus") === "true";
      const prefix = (lang === "en" && el.getAttribute("data-price-prefix-en") !== null)
        ? el.getAttribute("data-price-prefix-en")
        : (el.getAttribute("data-price-prefix") || "");
      const suffix = (lang === "en" && el.getAttribute("data-price-suffix-en") !== null)
        ? el.getAttribute("data-price-suffix-en")
        : (el.getAttribute("data-price-suffix") || "");
      if (usd === 0) {
        const meta = CURRENCY_META[state.currency] || CURRENCY_META.USD;
        el.textContent = `${prefix}${meta.symbol}0${mode === "nocode" ? "" : ` ${state.currency}`}${suffix}`;
        return;
      }
      if (usdMaxAttr !== null && usdMaxAttr !== "") {
        el.textContent = formatRange(usd, Number(usdMaxAttr), { mode, plus, prefix, suffix });
      } else {
        el.textContent = format(usd, { mode, plus, prefix, suffix });
      }
    });

    scope.querySelectorAll("[data-price-ref-usd]").forEach((el) => {
      const usd = Number(el.getAttribute("data-price-ref-usd"));
      if (!Number.isFinite(usd) || usd <= 0) return;
      const suffix = (lang === "en" && el.getAttribute("data-price-suffix-en") !== null)
        ? el.getAttribute("data-price-suffix-en")
        : (el.getAttribute("data-price-suffix") || "");
      el.textContent = formatSubReference(usd, { suffix, lang });
    });

    scope.querySelectorAll("[data-trm-badge]").forEach((el) => {
      const withSwitcher = el.getAttribute("data-trm-switcher") === "true";
      const notice = formatRateNotice(lang);
      if (!withSwitcher) {
        el.textContent = notice;
        return;
      }
      let span = el.querySelector(".turing-trm-text");
      let sel = el.querySelector("select.turing-trm-select");
      if (!span || !sel) {
        el.innerHTML = "";
        el.style.display = "inline-flex";
        el.style.flexWrap = "wrap";
        el.style.alignItems = "center";
        el.style.justifyContent = "center";
        el.style.gap = "8px";
        span = document.createElement("span");
        span.className = "turing-trm-text";
        sel = document.createElement("select");
        sel.className = "turing-trm-select";
        sel.setAttribute("aria-label", lang === "en" ? "Select country & currency" : "Cambiar país y moneda");
        sel.style.cssText = "background:rgba(15,23,42,.72);color:inherit;border:1px solid rgba(148,163,184,.35);border-radius:8px;padding:3px 8px;font-size:12px;font-weight:600;cursor:pointer;";
        SWITCHER_OPTIONS.forEach(([code, label]) => {
          const opt = document.createElement("option");
          opt.value = code;
          opt.textContent = label;
          sel.appendChild(opt);
        });
        sel.addEventListener("change", () => setCountry(sel.value, true));
        el.appendChild(span);
        el.appendChild(sel);
      }
      span.textContent = notice;
      if (Array.from(sel.options).some((o) => o.value === state.country)) {
        sel.value = state.country;
      } else {
        const cm = getCountryMeta(state.country);
        const opt = document.createElement("option");
        opt.value = state.country;
        opt.textContent = `${cm.flag} ${lang === "en" ? cm.nameEn : cm.nameEs} (${state.currency})`;
        sel.appendChild(opt);
        sel.value = state.country;
      }
    });
  }

  async function fetchFromApi(endpoint) {
    const controller = typeof AbortController !== "undefined" ? new AbortController() : null;
    const timer = controller ? setTimeout(() => controller.abort(), 5000) : null;
    try {
      const resp = await fetch(endpoint, {
        headers: { Accept: "application/json" },
        signal: controller ? controller.signal : undefined,
      });
      if (!resp.ok) return null;
      return await resp.json();
    } catch {
      return null;
    } finally {
      if (timer) clearTimeout(timer);
    }
  }

  async function fetchDirectFallback() {
    const [trmRows, fxData, geoData] = await Promise.all([
      fetchFromApi("https://www.datos.gov.co/resource/32sa-8pi3.json?$order=vigenciadesde%20DESC&$limit=1"),
      fetchFromApi("https://open.er-api.com/v6/latest/USD"),
      fetchFromApi("https://get.geojs.io/v1/ip/country.json"),
    ]);
    const out = { ok: false, rates: Object.assign({}, FALLBACK_RATES) };
    if (fxData && fxData.result === "success" && fxData.rates) {
      out.ok = true;
      out.fxDate = getBogotaDateStr();
      Object.keys(FALLBACK_RATES).forEach((k) => {
        if (Number(fxData.rates[k]) > 0) out.rates[k] = Math.round(Number(fxData.rates[k]) * 10000) / 10000;
      });
    }
    if (Array.isArray(trmRows) && trmRows[0] && Number(trmRows[0].valor) > 1500) {
      out.ok = true;
      out.trmCop = Math.round(Number(trmRows[0].valor) * 100) / 100;
      out.trmDate = String(trmRows[0].vigenciadesde || "").slice(0, 10) || getBogotaDateStr();
      out.trmSource = "Superintendencia Financiera de Colombia (TRM oficial)";
      out.rates.COP = out.trmCop;
    } else if (out.rates.COP > 1500) {
      out.trmCop = Math.round(out.rates.COP * 100) / 100;
      out.trmDate = out.fxDate || getBogotaDateStr();
      out.trmSource = "Tasa del día USD/COP";
    }
    if (geoData && geoData.country) {
      out.country = String(geoData.country).toUpperCase();
    }
    return out;
  }

  function init(opts) {
    if (initPromise && !(opts && opts.force)) return initPromise;
    const o = opts || {};
    const host = (global.location?.hostname || "").toLowerCase();
    const isSameOriginApi = host === "turingagentes.com" || host === "www.turingagentes.com" || host === "localhost" || host === "127.0.0.1" || host.endsWith(".sslip.io");
    const primaryEndpoint = o.endpoint || (isSameOriginApi ? "/api/fx" : "https://turingagentes.com/api/fx");

    // Pre-hidratar de inmediato con caché/timezone para 0 parpadeo
    if (document.readyState !== "loading") {
      hydrate(document);
    }

    initPromise = (async () => {
      const today = getBogotaDateStr();
      const cacheFresh = !o.force && cachedSnap && cachedSnap.trmDate === today && (Date.now() - Number(cachedSnap.fetchedAtMs || 0)) < CACHE_TTL_MS && cachedSnap.ipDetectedCountry;

      let data = null;
      if (!cacheFresh) {
        data = await fetchFromApi(primaryEndpoint);
        if (!data || !data.ok || !data.rates) {
          data = await fetchDirectFallback();
        }
      } else {
        data = cachedSnap;
      }

      if (data && data.ok) {
        if (Number(data.trmCop) > 1500) state.trmCop = Number(data.trmCop);
        if (data.trmDate) state.trmDate = data.trmDate;
        if (data.trmSource) state.trmSource = data.trmSource;
        if (data.fxDate) state.fxDate = data.fxDate;
        if (data.rates && typeof data.rates === "object") {
          state.rates = Object.assign({}, FALLBACK_RATES, data.rates, { USD: 1, COP: state.trmCop });
        }
        const detectedIpCountry = String(data.country || data.ipDetectedCountry || "").trim().toUpperCase();
        if (detectedIpCountry && detectedIpCountry.length === 2) {
          state.ipDetectedCountry = detectedIpCountry;
          if (!state.explicitCountry) {
            state.country = detectedIpCountry;
            state.currency = resolveCurrency(detectedIpCountry);
          }
        }
        state.fetchedAtMs = Date.now();
        safeSet(FX_CACHE_KEY, JSON.stringify({
          trmCop: state.trmCop,
          trmDate: state.trmDate,
          trmSource: state.trmSource,
          fxDate: state.fxDate,
          rates: state.rates,
          ipDetectedCountry: state.ipDetectedCountry,
          fetchedAtMs: state.fetchedAtMs,
        }));
      }

      state.ready = true;
      emitChange();
      return getState();
    })();

    return initPromise;
  }

  const api = {
    init,
    getState,
    setCountry,
    convert,
    format,
    formatRange,
    formatSubReference,
    formatRateNotice,
    resolveCurrency,
    roundLocalAmount,
    formatMoney,
    formatCompact,
    hydrate,
    onChange(fn) {
      if (typeof fn === "function") {
        listeners.add(fn);
        try { fn(getState()); } catch {}
      }
      return () => listeners.delete(fn);
    },
  };

  global.TuringPricing = api;

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", () => {
      hydrate(document);
      init();
    });
  } else {
    init();
  }
})(window);
