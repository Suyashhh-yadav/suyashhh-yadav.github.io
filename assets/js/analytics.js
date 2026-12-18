/* Portfolio analytics: Google Analytics 4 with opt-in consent.
   Measurement ID: G-MKCDEQNK1G
   No names, email addresses, contact-form contents, or device fingerprints are sent.
*/
(function () {
  "use strict";
  var GA_ID = "G-MKCDEQNK1G";
  var CONSENT_KEY = "portfolio_ga4_consent_v1";
  var gaLoaded = false;
  var pageEventSent = false;

  function getConsent() {
    try { return window.localStorage.getItem(CONSENT_KEY); }
    catch (err) { return null; }
  }
  function setConsent(value) {
    try { window.localStorage.setItem(CONSENT_KEY, value); return true; }
    catch (err) { return false; }
  }
  function pagePath() { return window.location.pathname || "/"; }
  function caseStudyName() {
    var path = pagePath().toLowerCase();
    var known = {
      "rental-business-analytics.html": "rental_business_analytics",
      "advertising-performance-analysis.html": "advertising_performance",
      "olist-ecommerce-analysis.html": "olist_ecommerce",
      "kickstarter-crowdfunding-analysis.html": "kickstarter_crowdfunding"
    };
    var keys = Object.keys(known);
    for (var i = 0; i < keys.length; i += 1) {
      if (path.slice(-keys[i].length) === keys[i]) return known[keys[i]];
    }
    return null;
  }
  function ensureGtagQueue() {
    window.dataLayer = window.dataLayer || [];
    window.gtag = window.gtag || function () { window.dataLayer.push(arguments); };
  }
  function sendEvent(name, params) {
    if (getConsent() !== "granted" || typeof window.gtag !== "function") return;
    var safe = params || {};
    safe.page_path = pagePath();
    window.gtag("event", name, safe);
  }
  function sendCaseStudyView() {
    var name = caseStudyName();
    if (!name || pageEventSent) return;
    pageEventSent = true;
    sendEvent("case_study_view", { case_study_name: name });
  }
  function loadGoogleAnalytics() {
    if (getConsent() !== "granted") return;
    if (gaLoaded) {
      if (typeof window.gtag === "function") {
        window.gtag("consent", "update", {
          analytics_storage: "granted", ad_storage: "denied",
          ad_user_data: "denied", ad_personalization: "denied"
        });
      }
      sendCaseStudyView();
      return;
    }
    ensureGtagQueue();
    window.gtag("consent", "default", {
      analytics_storage: "denied", ad_storage: "denied",
      ad_user_data: "denied", ad_personalization: "denied"
    });
    window.gtag("js", new Date());
    window.gtag("consent", "update", {
      analytics_storage: "granted", ad_storage: "denied",
      ad_user_data: "denied", ad_personalization: "denied"
    });
    window.gtag("config", GA_ID, {
      send_page_view: true,
      allow_google_signals: false,
      allow_ad_personalization_signals: false
    });
    var script = document.createElement("script");
    script.async = true;
    script.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(GA_ID);
    script.onerror = function () { gaLoaded = false; };
    document.head.appendChild(script);
    gaLoaded = true;
    sendCaseStudyView();
  }
  function hideBanner() {
    var banner = document.getElementById("portfolio-analytics-consent");
    if (banner) { banner.hidden = true; banner.setAttribute("aria-hidden", "true"); }
  }
  function showBanner() {
    var banner = document.getElementById("portfolio-analytics-consent");
    if (banner) {
      banner.hidden = false;
      banner.setAttribute("aria-hidden", "false");
      var first = banner.querySelector("button");
      if (first) first.focus();
    }
  }
  function clearAnalyticsCookies() {
    document.cookie.split(";").forEach(function (part) {
      var name = part.split("=")[0].trim();
      if (/^_ga(?:_|$)/.test(name)) {
        document.cookie = name + "=; Max-Age=0; path=/; SameSite=Lax";
        document.cookie = name + "=; Max-Age=0; path=/; domain=" + window.location.hostname + "; SameSite=Lax";
      }
    });
  }
  function applyChoice(choice) {
    if (choice !== "granted" && choice !== "denied") return;
    setConsent(choice);
    hideBanner();
    if (choice === "granted") loadGoogleAnalytics();
    else {
      if (typeof window.gtag === "function") {
        window.gtag("consent", "update", {
          analytics_storage: "denied", ad_storage: "denied",
          ad_user_data: "denied", ad_personalization: "denied"
        });
      }
      clearAnalyticsCookies();
    }
  }
  function addConsentBanner() {
    if (document.getElementById("portfolio-analytics-consent")) return;
    var banner = document.createElement("section");
    banner.id = "portfolio-analytics-consent";
    banner.className = "portfolio-consent";
    banner.setAttribute("role", "dialog");
    banner.setAttribute("aria-labelledby", "portfolio-consent-title");
    banner.setAttribute("aria-describedby", "portfolio-consent-copy");
    banner.setAttribute("aria-hidden", "true");
    banner.hidden = true;
    banner.innerHTML =
      '<div class="portfolio-consent__copy">' +
        '<strong id="portfolio-consent-title">Help improve this portfolio?</strong>' +
        '<p id="portfolio-consent-copy">Optional Google Analytics measures page visits, traffic sources and actions such as resume or project-link clicks. Analytics storage is used only if you allow it. No names, email addresses or contact-form contents are sent to Analytics. You can reject or change your choice at any time.</p>' +
        '<a class="portfolio-consent__privacy" href="privacy.html">Privacy &amp; analytics details</a>' +
      '</div>' +
      '<div class="portfolio-consent__actions">' +
        '<button type="button" class="portfolio-consent__accept" data-ga-consent="granted">Accept analytics</button>' +
        '<button type="button" class="portfolio-consent__reject" data-ga-consent="denied">Reject</button>' +
      '</div>';
    document.body.appendChild(banner);
    banner.addEventListener("click", function (event) {
      var button = event.target.closest("[data-ga-consent]");
      if (button) applyChoice(button.getAttribute("data-ga-consent"));
    });
  }
  function readableText(element) {
    return (element.innerText || element.textContent || "").replace(/\s+/g, " ").trim().slice(0, 80);
  }
  function trackClick(event) {
    var target = event.target;
    if (!target || !target.closest) return;
    var dashboard = target.closest(".lightbox-trigger");
    if (dashboard) {
      sendEvent("dashboard_preview_click", {
        dashboard_title: (dashboard.getAttribute("data-title") || readableText(dashboard) || "Dashboard").slice(0, 100)
      });
      return;
    }
    var element = target.closest("a, button");
    if (!element) return;
    var href = element.getAttribute("href") || "";
    var lower = href.toLowerCase();
    var text = readableText(element);

    if (lower.indexOf(".pdf") !== -1 && lower.indexOf("resume") !== -1) {
      sendEvent("resume_click", { link_text: text || "Resume", link_type: "resume_pdf" });
      return;
    }
    if (lower.indexOf("github.com/") !== -1) {
      sendEvent("github_click", { link_text: text || "GitHub project", destination_host: "github.com" });
      return;
    }
    var caseLink = lower.match(/(rental-business-analytics|advertising-performance-analysis|olist-ecommerce-analysis|kickstarter-crowdfunding-analysis)\.html/);
    if (caseLink) {
      sendEvent("case_study_click", { case_study_name: caseLink[1].replace(/-/g, "_") });
      return;
    }
    if (lower === "#contact" || lower.indexOf("mailto:") === 0 || lower.indexOf("tel:") === 0 ||
        (element.tagName === "BUTTON" && (element.getAttribute("onclick") || "").indexOf("copyEmail") !== -1)) {
      var method = lower.indexOf("mailto:") === 0 ? "email_link" :
        lower.indexOf("tel:") === 0 ? "phone_link" : lower === "#contact" ? "contact_section" : "copy_email";
      sendEvent("contact_click", { contact_method: method });
      return;
    }
  }
  function init() {
    addConsentBanner();
    document.addEventListener("click", trackClick, true);
    var form = document.getElementById("contact-form");
    if (form) form.addEventListener("submit", function () {
      /* Do not read or transmit any form fields. */
      sendEvent("contact_form_submit", { form_name: "portfolio_contact_form" });
    }, true);

    var choice = getConsent();
    if (choice === "granted") loadGoogleAnalytics();
    else if (choice === "denied") hideBanner();
    else showBanner();
  }
  window.portfolioAnalyticsConsent = {
    openSettings: showBanner,
    accept: function () { applyChoice("granted"); },
    reject: function () { applyChoice("denied"); },
    getChoice: getConsent
  };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
