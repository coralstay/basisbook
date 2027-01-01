// ---
// title: docs.app
// description: 'basisbook GitHub Pages 쇼케이스 순수 DOM 렌더러 · C4 시스템 지도 · 11슬라이스 · 정형검증 배너 · OpenAPI 3.1 탐색기 · 4축 기술스택 · 강화 마크다운 모달 리더'
// authors: [coralstay, ai-antigravity]
// license: MIT
// status: draft
// created_date: '2026-12-28'
// updated_date: '2027-01-02'
// ---
// [왜] 원시 HTML 삽입이나 동적 코드 평가 없이 순수 DOM·SVG API만으로 settlebook 동급 인터랙티브 C4 지도,
//   5대 페르소나, 6대 액터, 11슬라이스, OpenAPI 3.1 55경로, 4축 기술 스택, 69개 유즈케이스, 강화 모달을 안전하게 렌더링한다.
// [동작] 입력: window.BASISBOOK_SHOWCASE_DATA (또는 로컬 ./data.json 폴백) ->
//   처리: 허용 오리진 URL 검증, 순수 DOM/SVG 노드 조립, 필터·검색·페이지네이션·키보드 네비게이션, 인접 문서 모달 이동 ->
//   출력: docs/index.html 전 섹션 및 doc-reader-dialog 갱신.
// [확인] node --check docs/app.js, python3 -B scripts/build_site.py --check --strict --json, scripts/test_showcase_site.py.
// [한계] 오프라인 정적 JSON 데이터만 읽으며 실시간 백엔드 호출은 수행하지 않는다.

(function () {
  "use strict";

  const SVG_NS = "http://www.w3.org/2000/svg";
  const SAFE_GITHUB_PREFIX = "https://github.com/coralstay/basisbook/";
  const SAFE_DIAGRAM_SVG_PATTERN = /^diagrams\/mmd-[0-9a-f]{16}\.svg$/;
  const TABLE_PAGE_SIZE = 15;
  const TECH_PAGE_SIZE = 10;

  const uiState = {
    dataset: null,
    activePersonaId: null,
    activeActorCode: null,
    activeViewpoint: "all",
    onboardingQuery: "",
    activeUseCaseCategory: "all",
    useCaseQuery: "",
    activeExperimentCategory: "all",
    activeHttpMethod: "all",
    openapiQuery: "",
    openapiPage: 0,
    portsQuery: "",
    activeTechDomain: "all",
    techQuery: "",
    techPage: 0,
    modalEntries: [],
    modalIndex: 0,
  };

  function createElement(tagName, className, textValue) {
    const element = document.createElement(tagName);
    if (className) {
      element.className = className;
    }
    if (textValue !== undefined && textValue !== null) {
      element.textContent = String(textValue);
    }
    return element;
  }

  function createSvgElement(tagName, attributes, textValue) {
    const element = document.createElementNS(SVG_NS, tagName);
    if (attributes) {
      Object.keys(attributes).forEach(function (attrKey) {
        if (attributes[attrKey] !== undefined && attributes[attrKey] !== null) {
          element.setAttribute(attrKey, String(attributes[attrKey]));
        }
      });
    }
    if (textValue !== undefined && textValue !== null) {
      element.textContent = String(textValue);
    }
    return element;
  }

  function clearChildren(container) {
    while (container && container.firstChild) {
      container.removeChild(container.firstChild);
    }
  }

  function setText(elementId, textValue) {
    const targetNode = document.getElementById(elementId);
    if (targetNode) {
      targetNode.textContent = String(textValue);
    }
  }

  function truncateLabel(rawText, maxChars) {
    const cleaned = String(rawText || "").trim();
    return cleaned.length > maxChars ? cleaned.slice(0, maxChars - 1) + "…" : cleaned;
  }

  function splitTwoLines(rawText, maxLineChars) {
    const cleaned = String(rawText || "").trim();
    if (cleaned.length <= maxLineChars) {
      return [cleaned, ""];
    }
    const breakPos = cleaned.lastIndexOf(" ", maxLineChars);
    if (breakPos > 6) {
      return [cleaned.slice(0, breakPos), truncateLabel(cleaned.slice(breakPos + 1), maxLineChars)];
    }
    return [cleaned.slice(0, maxLineChars), truncateLabel(cleaned.slice(maxLineChars), maxLineChars)];
  }

  function isAllowlistedExternalUrl(rawUrl) {
    if (typeof rawUrl !== "string" || rawUrl.indexOf("\\") !== -1) {
      return false;
    }
    try {
      const parsedUrl = new URL(rawUrl);
      if (parsedUrl.protocol !== "https:" || parsedUrl.origin !== "https://github.com") {
        return false;
      }
      return (
        parsedUrl.pathname === "/coralstay/basisbook" ||
        parsedUrl.pathname.indexOf("/coralstay/basisbook/") === 0
      );
    } catch (_error) {
      return false;
    }
  }

  function createSafeExternalLink(href, labelText, className) {
    const anchor = createElement("a", className || "inline-link", labelText);
    if (isAllowlistedExternalUrl(href)) {
      anchor.href = href;
      anchor.target = "_blank";
      anchor.rel = "noopener noreferrer";
    }
    return anchor;
  }

  function resolveRelativePathSegments(baseDocPath, targetHref) {
    const cleanTarget = String(targetHref || "").trim();
    if (!cleanTarget || cleanTarget.indexOf("#") === 0 || cleanTarget.indexOf("\\") !== -1) {
      return null;
    }
    if (/^[a-z][a-z0-9+.-]*:/i.test(cleanTarget) || cleanTarget.indexOf("//") === 0) {
      return null;
    }
    const hashIndex = cleanTarget.indexOf("#");
    const relativePart = hashIndex === -1 ? cleanTarget : cleanTarget.slice(0, hashIndex);
    const fragmentPart = hashIndex === -1 ? "" : cleanTarget.slice(hashIndex);
    const baseSegments = String(baseDocPath || "docs/anatomy/00_full_dependency_blueprint.md").split("/");
    baseSegments.pop();
    const combinedSegments = baseSegments.concat(relativePart.split("/"));
    const normalizedSegments = [];
    for (let idx = 0; idx < combinedSegments.length; idx += 1) {
      const segment = combinedSegments[idx];
      if (!segment || segment === ".") {
        continue;
      }
      if (segment === "..") {
        if (normalizedSegments.length === 0) {
          return null;
        }
        normalizedSegments.pop();
      } else {
        normalizedSegments.push(segment);
      }
    }
    if (normalizedSegments.length === 0) {
      return null;
    }
    return { repoPath: normalizedSegments.join("/"), fragment: fragmentPart };
  }

  function findReadableDocumentByPath(repoPath) {
    if (!uiState.dataset || !repoPath) {
      return null;
    }
    const candidates = []
      .concat(uiState.dataset.anatomy_chapters || [])
      .concat(uiState.dataset.reference_pillars || [])
      .concat((uiState.dataset.onboarding && uiState.dataset.onboarding.slices) || [])
      .concat((uiState.dataset.onboarding && uiState.dataset.onboarding.actor_handbooks) || []);
    for (let idx = 0; idx < candidates.length; idx += 1) {
      if (candidates[idx] && candidates[idx].path === repoPath && candidates[idx].markdown) {
        return candidates[idx];
      }
    }
    return null;
  }

  function fallbackCopyText(textValue) {
    const helper = createElement("textarea", "sr-only");
    helper.value = textValue;
    helper.setAttribute("readonly", "readonly");
    document.body.appendChild(helper);
    helper.select();
    try {
      document.execCommand("copy");
    } catch (_ignore) {
      // Ignore unsupported legacy copy fallback
    }
    document.body.removeChild(helper);
  }

  function bindCopyButton(buttonElement, commandText) {
    const originalLabel = buttonElement.textContent;
    let resetTimerId = null;
    buttonElement.addEventListener("click", function () {
      const markCopied = function () {
        buttonElement.textContent = "복사됨";
        if (resetTimerId !== null) {
          window.clearTimeout(resetTimerId);
        }
        resetTimerId = window.setTimeout(function () {
          buttonElement.textContent = originalLabel;
          resetTimerId = null;
        }, 1200);
      };
      if (navigator.clipboard && typeof navigator.clipboard.writeText === "function") {
        navigator.clipboard.writeText(commandText).then(markCopied, function () {
          fallbackCopyText(commandText);
          markCopied();
        });
      } else {
        fallbackCopyText(commandText);
        markCopied();
      }
    });
  }

  function appendCommandBar(parentElement, commandText, captionText) {
    if (captionText) {
      parentElement.appendChild(createElement("div", "cmd-label", captionText));
    }
    const bar = createElement("div", "cmd-bar");
    bar.appendChild(createElement("code", "", commandText));
    const copyButton = createElement("button", "btn-copy", "복사");
    copyButton.type = "button";
    bindCopyButton(copyButton, commandText);
    bar.appendChild(copyButton);
    parentElement.appendChild(bar);
  }

  function appendInlineMarkdown(parentNode, rawText, baseDocPath) {
    const tokenPattern = /\[([^\]]+)\]\(([^)\s]+)\)|`([^`]+)`|\*\*([^*]+)\*\*|\*(?!\s)([^*]+?)(?<!\s)\*/g;
    let cursor = 0;
    let match = tokenPattern.exec(rawText);
    while (match !== null) {
      if (match.index > cursor) {
        parentNode.appendChild(document.createTextNode(rawText.slice(cursor, match.index)));
      }
      if (match[1] !== undefined && match[2] !== undefined) {
        if (isAllowlistedExternalUrl(match[2])) {
          parentNode.appendChild(createSafeExternalLink(match[2], match[1], "inline-link"));
        } else {
          const resolved = resolveRelativePathSegments(baseDocPath, match[2]);
          if (resolved) {
            const readableDoc = findReadableDocumentByPath(resolved.repoPath);
            if (readableDoc) {
              const chapterBtn = createElement("button", "doc-chapter-link", match[1]);
              chapterBtn.type = "button";
              chapterBtn.addEventListener("click", function () {
                openDocumentModal([readableDoc], 0);
              });
              parentNode.appendChild(chapterBtn);
            } else {
              const targetUrl = SAFE_GITHUB_PREFIX + "blob/main/" + resolved.repoPath + resolved.fragment;
              parentNode.appendChild(createSafeExternalLink(targetUrl, match[1], "inline-link"));
            }
          } else {
            parentNode.appendChild(document.createTextNode(match[1]));
          }
        }
      } else if (match[3] !== undefined) {
        parentNode.appendChild(createElement("code", "", match[3]));
      } else if (match[4] !== undefined) {
        parentNode.appendChild(createElement("strong", "", match[4]));
      } else if (match[5] !== undefined) {
        parentNode.appendChild(createElement("em", "", match[5]));
      }
      cursor = tokenPattern.lastIndex;
      match = tokenPattern.exec(rawText);
    }
    if (cursor < rawText.length) {
      parentNode.appendChild(document.createTextNode(rawText.slice(cursor)));
    }
  }

  function renderSafeMarkdown(container, markdownText, baseDocPath, mermaidSvgPaths) {
    clearChildren(container);
    const lines = String(markdownText || "").split(/\r?\n/);
    let index = 0;
    let mermaidIndex = 0;
    const svgPathList = Array.isArray(mermaidSvgPaths) ? mermaidSvgPaths : [];

    while (index < lines.length) {
      const line = lines[index];
      const trimmed = line.trim();
      if (!trimmed || trimmed.indexOf("<!--") === 0) {
        index += 1;
        continue;
      }
      if (trimmed === "---" || trimmed === "***") {
        container.appendChild(document.createElement("hr"));
        index += 1;
        continue;
      }
      if (trimmed.indexOf("```") === 0) {
        const fenceLanguage = trimmed.slice(3).trim().toLowerCase();
        const codeLines = [];
        index += 1;
        while (index < lines.length && lines[index].trim().indexOf("```") !== 0) {
          codeLines.push(lines[index]);
          index += 1;
        }
        const sourceText = codeLines.join("\n");
        if (fenceLanguage === "mermaid") {
          const candidateSvg = svgPathList[mermaidIndex] || "";
          mermaidIndex += 1;
          if (SAFE_DIAGRAM_SVG_PATTERN.test(candidateSvg)) {
            const figure = createElement("figure", "mermaid-figure");
            const openLink = createElement("a", "mermaid-open-link");
            openLink.href = candidateSvg;
            openLink.target = "_blank";
            openLink.rel = "noopener noreferrer";
            const img = createElement("img", "mermaid-svg");
            img.src = candidateSvg;
            img.alt = "Mermaid 다이어그램 " + String(mermaidIndex);
            img.loading = "lazy";
            openLink.appendChild(img);
            figure.appendChild(openLink);
            const caption = createElement("figcaption", "mermaid-caption");
            caption.appendChild(createElement("span", "", "다이어그램을 클릭하면 새 탭에서 벡터(SVG) 원본으로 확대할 수 있습니다."));
            const details = createElement("details", "mermaid-source-details");
            details.appendChild(createElement("summary", "", "Mermaid 원본 문법 보기"));
            const sourcePre = createElement("pre");
            sourcePre.appendChild(createElement("code", "", sourceText));
            details.appendChild(sourcePre);
            caption.appendChild(details);
            figure.appendChild(caption);
            container.appendChild(figure);
            index += 1;
            continue;
          }
        }
        const preBlock = createElement("pre");
        preBlock.appendChild(createElement("code", "", sourceText));
        container.appendChild(preBlock);
        index += 1;
        continue;
      }
      const headingMatch = /^(#{1,4})\s+(.+)$/.exec(trimmed);
      if (headingMatch) {
        const headingTag = "h" + String(headingMatch[1].length);
        const headingNode = createElement(headingTag);
        appendInlineMarkdown(headingNode, headingMatch[2], baseDocPath);
        container.appendChild(headingNode);
        index += 1;
        continue;
      }
      if (trimmed.indexOf("> ") === 0) {
        const quote = createElement("blockquote");
        while (index < lines.length && lines[index].trim().indexOf("> ") === 0) {
          const quotePara = createElement("p");
          appendInlineMarkdown(quotePara, lines[index].trim().slice(2), baseDocPath);
          quote.appendChild(quotePara);
          index += 1;
        }
        container.appendChild(quote);
        continue;
      }
      if (/^[-*]\s+/.test(trimmed) || /^\d+\.\s+/.test(trimmed)) {
        const isOrdered = /^\d+\.\s+/.test(trimmed);
        const listElement = createElement(isOrdered ? "ol" : "ul");
        while (index < lines.length) {
          const curTrimmed = lines[index].trim();
          const itemMatch = isOrdered ? /^\d+\.\s+(.+)$/.exec(curTrimmed) : /^[-*]\s+(.+)$/.exec(curTrimmed);
          if (!itemMatch) {
            break;
          }
          const itemElement = createElement("li");
          appendInlineMarkdown(itemElement, itemMatch[1], baseDocPath);
          listElement.appendChild(itemElement);
          index += 1;
        }
        container.appendChild(listElement);
        continue;
      }
      if (trimmed.indexOf("|") === 0 && index + 1 < lines.length && lines[index + 1].trim().indexOf("|") === 0) {
        const tableWrap = createElement("div", "table-wrap");
        const tableElement = createElement("table", "data-table");
        const headerCells = trimmed.slice(1, -1).split("|").map(function (cell) { return cell.trim(); });
        const thead = createElement("thead");
        const headerRow = createElement("tr");
        headerCells.forEach(function (cellText) {
          const th = createElement("th");
          appendInlineMarkdown(th, cellText, baseDocPath);
          headerRow.appendChild(th);
        });
        thead.appendChild(headerRow);
        tableElement.appendChild(thead);
        const tbody = createElement("tbody");
        index += 2;
        while (index < lines.length && lines[index].trim().indexOf("|") === 0) {
          const rowCells = lines[index].trim().slice(1, -1).split("|").map(function (cell) { return cell.trim(); });
          const rowElement = createElement("tr");
          rowCells.forEach(function (cellText) {
            const td = createElement("td");
            appendInlineMarkdown(td, cellText, baseDocPath);
            rowElement.appendChild(td);
          });
          tbody.appendChild(rowElement);
          index += 1;
        }
        tableElement.appendChild(tbody);
        tableWrap.appendChild(tableElement);
        container.appendChild(tableWrap);
        continue;
      }
      const paragraph = createElement("p");
      appendInlineMarkdown(paragraph, trimmed, baseDocPath);
      container.appendChild(paragraph);
      index += 1;
    }
  }

  function renderModalEntry() {
    const dialog = document.getElementById("doc-reader-dialog");
    const entry = uiState.modalEntries[uiState.modalIndex];
    if (!dialog || !entry) {
      return;
    }
    setText("doc-reader-title", entry.title);
    setText("doc-reader-meta", entry.path);
    setText("doc-reader-progress", String(uiState.modalIndex + 1) + " / " + String(uiState.modalEntries.length));
    const githubLink = document.getElementById("doc-reader-github");
    if (githubLink && isAllowlistedExternalUrl(entry.github_url)) {
      githubLink.href = entry.github_url;
    }
    const prevButton = document.getElementById("doc-reader-prev");
    const nextButton = document.getElementById("doc-reader-next");
    if (prevButton) {
      prevButton.disabled = uiState.modalIndex <= 0;
    }
    if (nextButton) {
      nextButton.disabled = uiState.modalIndex >= uiState.modalEntries.length - 1;
    }
    renderSafeMarkdown(
      document.getElementById("doc-reader-body"),
      entry.markdown,
      entry.path,
      entry.mermaid_svg_paths
    );
  }

  function openDocumentModal(entries, startIndex) {
    const dialog = document.getElementById("doc-reader-dialog");
    if (!dialog || !entries || entries.length === 0) {
      return;
    }
    uiState.modalEntries = entries;
    uiState.modalIndex = Math.max(0, Math.min(startIndex || 0, entries.length - 1));
    renderModalEntry();
    if (typeof dialog.showModal === "function" && !dialog.open) {
      dialog.showModal();
    }
  }

  function buildFlowSvgElement(steps, ariaLabel) {
    const safeSteps = Array.isArray(steps) ? steps.slice(0, 5) : [];
    if (safeSteps.length === 0) {
      return null;
    }
    const count = safeSteps.length;
    const boxWidth = 186;
    const boxHeight = 56;
    const gap = 24;
    const padX = 10;
    const padY = 10;
    const totalWidth = padX * 2 + count * boxWidth + Math.max(0, count - 1) * gap;
    const totalHeight = padY * 2 + boxHeight;

    const svg = createSvgElement("svg", {
      class: "slice-flow-svg",
      viewBox: "0 0 " + totalWidth + " " + totalHeight,
      role: "img",
      "aria-label": ariaLabel || "슬라이스 흐름 다이어그램",
    });

    safeSteps.forEach(function (stepText, idx) {
      const x = padX + idx * (boxWidth + gap);
      const y = padY;
      const group = createSvgElement("g", { class: "svg-flow-step" });
      group.appendChild(createSvgElement("title", null, "STEP " + String(idx + 1) + ": " + String(stepText)));
      const boxClass = idx === 0
        ? "svg-flow-box svg-flow-box-start"
        : (idx === count - 1 ? "svg-flow-box svg-flow-box-end" : "svg-flow-box");
      group.appendChild(createSvgElement("rect", { class: boxClass, x: x, y: y, width: boxWidth, height: boxHeight, rx: 10 }));
      group.appendChild(createSvgElement("text", { class: "svg-flow-index", x: x + 10, y: y + 16 }, "STEP " + String(idx + 1)));
      const lines = splitTwoLines(stepText, 22);
      group.appendChild(createSvgElement("text", { class: "svg-flow-label", x: x + 10, y: lines[1] ? y + 32 : y + 38 }, lines[0]));
      if (lines[1]) {
        group.appendChild(createSvgElement("text", { class: "svg-flow-label-sub", x: x + 10, y: y + 46 }, lines[1]));
      }
      svg.appendChild(group);

      if (idx < count - 1) {
        const ax1 = x + boxWidth + 3;
        const ax2 = x + boxWidth + gap - 4;
        const midY = y + boxHeight / 2;
        svg.appendChild(createSvgElement("line", { class: "svg-flow-arrow", x1: ax1, y1: midY, x2: ax2 - 4, y2: midY }));
        svg.appendChild(createSvgElement("polygon", {
          class: "svg-flow-arrowhead",
          points: String(ax2 - 6) + "," + String(midY - 4) + " " + String(ax2) + "," + String(midY) + " " + String(ax2 - 6) + "," + String(midY + 4),
        }));
      }
    });
    return svg;
  }

  function syncViewpointPillStates() {
    const pillsRoot = document.getElementById("onboarding-viewpoint-pills");
    if (!pillsRoot) {
      return;
    }
    pillsRoot.querySelectorAll(".pill").forEach(function (button) {
      const active = button.getAttribute("data-viewpoint") === uiState.activeViewpoint;
      button.classList.toggle("active", active);
      button.setAttribute("aria-pressed", active ? "true" : "false");
    });
  }

  function renderOnboardingSystemMap(onboarding) {
    const container = document.getElementById("onboarding-system-map");
    if (!container || !onboarding) {
      return;
    }
    clearChildren(container);

    const actors = Array.isArray(onboarding.actors) ? onboarding.actors : [];
    const viewpoints = Array.isArray(onboarding.viewpoints) ? onboarding.viewpoints : [];
    const coreNodes = [
      { title: "L1 로컬 웹 워크스페이스 (5역할)", sub: "/hub · /shop · /ops · /partner · /audit (무CDN CSP)", y: 56 },
      { title: "L2 FastAPI 5단계 입구 방어선", sub: "413 · 429 LRU · 401 · 428 · 422 비반사 차단", y: 146 },
      { title: "L3 순수 Python 3.14 도메인 코어", sub: "22패키지 · 외부의존 0 · Decimal · 15업역 면책", y: 236 },
      { title: "L4 SQLite 3 (v2) · 정형/CI 게이트", sub: "기준 팩 · 해시 체인 · Alloy/TLA+/Z3 · 16워크플로", y: 326 },
    ];

    const svg = createSvgElement("svg", {
      class: "system-map-svg",
      viewBox: "0 0 1120 420",
      role: "group",
      "aria-label": "basisbook 6대 액터군, 4계층 코어, 4대 관점 인터랙티브 지도",
    });

    svg.appendChild(createSvgElement("text", { class: "svg-col-head", x: 24, y: 28 }, "1. 6대 액터군 · 17액터 (클릭 필터)"));
    svg.appendChild(createSvgElement("text", { class: "svg-col-head", x: 386, y: 28 }, "2. basisbook 런타임 · 검증 코어"));
    svg.appendChild(createSvgElement("text", { class: "svg-col-head", x: 794, y: 28 }, "3. 4대 관점 · 11슬라이스 (클릭 필터)"));

    const edgesLayer = createSvgElement("g");
    svg.appendChild(edgesLayer);

    const actorPositions = actors.map(function (actor, idx) {
      return { actor: actor, x: 24, y: 46 + idx * 60, w: 292, h: 48 };
    });
    const vpPositions = viewpoints.map(function (vp, idx) {
      return { vp: vp, x: 794, y: 56 + idx * 90, w: 302, h: 72 };
    });

    actorPositions.forEach(function (item, idx) {
      const targetCore = coreNodes[Math.min(coreNodes.length - 1, Math.floor((idx * coreNodes.length) / Math.max(1, actorPositions.length)))];
      const active = uiState.activeActorCode === item.actor.code;
      const x1 = item.x + item.w;
      const y1 = item.y + item.h / 2;
      const x2 = 386;
      const y2 = targetCore.y + 34;
      const cx = (x1 + x2) / 2;
      edgesLayer.appendChild(createSvgElement("path", {
        class: active ? "svg-edge svg-edge-active" : "svg-edge",
        d: "M " + x1 + " " + y1 + " C " + cx + " " + y1 + ", " + cx + " " + y2 + ", " + x2 + " " + y2,
      }));
    });

    vpPositions.forEach(function (item, idx) {
      const sourceCore = coreNodes[Math.min(coreNodes.length - 1, idx)];
      const active = uiState.activeViewpoint === item.vp.id;
      const x1 = 386 + 332;
      const y1 = sourceCore.y + 34;
      const x2 = item.x;
      const y2 = item.y + item.h / 2;
      const cx = (x1 + x2) / 2;
      edgesLayer.appendChild(createSvgElement("path", {
        class: active ? "svg-edge svg-edge-active" : "svg-edge",
        d: "M " + x1 + " " + y1 + " C " + cx + " " + y1 + ", " + cx + " " + y2 + ", " + x2 + " " + y2,
      }));
    });

    coreNodes.forEach(function (coreItem, idx) {
      const group = createSvgElement("g", { class: "svg-node svg-core-node" });
      group.appendChild(createSvgElement("rect", { class: "svg-box svg-box-core", x: 386, y: coreItem.y, width: 332, height: 68, rx: 12 }));
      group.appendChild(createSvgElement("text", { class: "svg-node-title", x: 402, y: coreItem.y + 27 }, truncateLabel(coreItem.title, 36)));
      group.appendChild(createSvgElement("text", { class: "svg-node-sub", x: 402, y: coreItem.y + 49 }, truncateLabel(coreItem.sub, 42)));
      svg.appendChild(group);
      if (idx < coreNodes.length - 1) {
        svg.appendChild(createSvgElement("line", { class: "svg-core-link", x1: 552, y1: coreItem.y + 68, x2: 552, y2: coreNodes[idx + 1].y }));
      }
    });

    actorPositions.forEach(function (item) {
      const isActive = uiState.activeActorCode === item.actor.code;
      const group = createSvgElement("g", {
        class: isActive ? "svg-node active" : "svg-node",
        "data-actor-code": item.actor.code,
        tabindex: "0",
        role: "button",
        "aria-label": item.actor.name + " 필터링",
        "aria-pressed": isActive ? "true" : "false",
      });
      group.appendChild(createSvgElement("rect", {
        class: isActive ? "svg-box svg-box-actor active" : "svg-box svg-box-actor",
        x: item.x, y: item.y, width: item.w, height: item.h, rx: 10,
      }));
      group.appendChild(createSvgElement("text", { class: "svg-node-title", x: item.x + 12, y: item.y + 20 }, truncateLabel(item.actor.name, 30)));
      group.appendChild(createSvgElement("text", { class: "svg-node-sub", x: item.x + 12, y: item.y + 38 }, truncateLabel(item.actor.token + " · " + (item.actor.slices || []).join(","), 38)));
      function selectActor(restoreFocus) {
        uiState.activeActorCode = uiState.activeActorCode === item.actor.code ? null : item.actor.code;
        uiState.activePersonaId = null;
        uiState.activeViewpoint = "all";
        syncViewpointPillStates();
        renderOnboardingHub(onboarding);
        if (restoreFocus) {
          const target = document.querySelector('#onboarding-system-map [data-actor-code="' + item.actor.code + '"]');
          if (target && typeof target.focus === "function") {
            target.focus();
          }
        }
      }
      group.addEventListener("click", function () { selectActor(false); });
      group.addEventListener("keydown", function (event) {
        if (event.key === "Enter" || event.key === " ") {
          event.preventDefault();
          selectActor(true);
        }
      });
      svg.appendChild(group);
    });

    vpPositions.forEach(function (item) {
      const isActive = uiState.activeViewpoint === item.vp.id;
      const matchingCount = (onboarding.slices || []).filter(function (slice) { return slice.viewpoint === item.vp.id; }).length;
      const group = createSvgElement("g", {
        class: isActive ? "svg-node active" : "svg-node",
        "data-vp-id": item.vp.id,
        tabindex: "0",
        role: "button",
        "aria-label": item.vp.label + " 필터링",
        "aria-pressed": isActive ? "true" : "false",
      });
      group.appendChild(createSvgElement("rect", {
        class: isActive ? "svg-box svg-box-vp active" : "svg-box svg-box-vp",
        x: item.x, y: item.y, width: item.w, height: item.h, rx: 12,
      }));
      group.appendChild(createSvgElement("text", { class: "svg-node-title", x: item.x + 14, y: item.y + 30 }, truncateLabel(item.vp.label, 30)));
      group.appendChild(createSvgElement("text", { class: "svg-node-sub", x: item.x + 14, y: item.y + 52 }, "수직 슬라이스 " + String(matchingCount) + "건 · 클릭 필터"));
      function selectViewpoint(restoreFocus) {
        uiState.activeViewpoint = uiState.activeViewpoint === item.vp.id ? "all" : item.vp.id;
        uiState.activePersonaId = null;
        uiState.activeActorCode = null;
        syncViewpointPillStates();
        renderOnboardingHub(onboarding);
        if (restoreFocus) {
          const target = document.querySelector('#onboarding-system-map [data-vp-id="' + item.vp.id + '"]');
          if (target && typeof target.focus === "function") {
            target.focus();
          }
        }
      }
      group.addEventListener("click", function () { selectViewpoint(false); });
      group.addEventListener("keydown", function (event) {
        if (event.key === "Enter" || event.key === " ") {
          event.preventDefault();
          selectViewpoint(true);
        }
      });
      svg.appendChild(group);
    });

    container.appendChild(svg);
  }

  function renderOnboardingHub(onboarding) {
    if (!onboarding) {
      return;
    }
    renderOnboardingSystemMap(onboarding);

    const formalRoot = document.getElementById("formal-verification-banner");
    if (formalRoot) {
      clearChildren(formalRoot);
      (onboarding.formal_guarantees || []).forEach(function (item) {
        const card = createElement("article", "formal-card");
        const head = createElement("div", "card-head");
        head.appendChild(createElement("span", "badge", item.badge));
        head.appendChild(createElement("span", "chip chip-pass", item.metric));
        card.appendChild(head);
        card.appendChild(createElement("strong", "", item.title));
        card.appendChild(createElement("p", "table-footnote", item.detail));
        appendCommandBar(card, item.verify_command);
        formalRoot.appendChild(card);
      });
    }

    const personasRoot = document.getElementById("reader-personas-grid");
    if (personasRoot) {
      clearChildren(personasRoot);
      (onboarding.reader_personas || []).forEach(function (persona) {
        const isActive = uiState.activePersonaId === persona.id;
        const button = createElement("button", isActive ? "persona-card active" : "persona-card");
        button.type = "button";
        button.setAttribute("aria-pressed", isActive ? "true" : "false");
        button.appendChild(createElement("span", "badge", persona.badge));
        button.appendChild(createElement("strong", "", persona.title));
        button.appendChild(createElement("p", "", persona.goal));
        button.appendChild(createElement("div", "cmd-label", "권장 순서: " + (persona.recommended_slices || []).join(" → ")));
        button.addEventListener("click", function () {
          uiState.activePersonaId = uiState.activePersonaId === persona.id ? null : persona.id;
          uiState.activeActorCode = null;
          uiState.activeViewpoint = "all";
          syncViewpointPillStates();
          renderOnboardingHub(onboarding);
        });
        personasRoot.appendChild(button);
      });
    }

    const actorsRoot = document.getElementById("actor-matrix-grid");
    if (actorsRoot) {
      clearChildren(actorsRoot);
      (onboarding.actors || []).forEach(function (actor) {
        const isActive = uiState.activeActorCode === actor.code;
        const button = createElement("button", isActive ? "actor-card active" : "actor-card");
        button.type = "button";
        button.setAttribute("aria-pressed", isActive ? "true" : "false");
        const head = createElement("div", "card-head");
        head.appendChild(createElement("span", "badge", actor.code));
        head.appendChild(createElement("span", "chip", actor.token));
        button.appendChild(head);
        button.appendChild(createElement("strong", "", actor.name));
        button.appendChild(createElement("p", "", actor.summary));
        button.appendChild(createElement("div", "cmd-label", "경계: " + actor.auth_boundary));
        button.appendChild(createElement("div", "cmd-label", "슬라이스: " + (actor.slices || []).join(", ")));
        button.addEventListener("click", function () {
          uiState.activeActorCode = uiState.activeActorCode === actor.code ? null : actor.code;
          uiState.activePersonaId = null;
          uiState.activeViewpoint = "all";
          syncViewpointPillStates();
          renderOnboardingHub(onboarding);
        });
        actorsRoot.appendChild(button);
      });
    }

    renderActorHandbooks(onboarding);
    renderSlicesGrid(onboarding);
  }

  function renderActorHandbooks(onboarding) {
    const grid = document.getElementById("actor-handbooks-grid");
    if (!grid) {
      return;
    }
    const allHandbooks = Array.isArray(onboarding.actor_handbooks) ? onboarding.actor_handbooks : [];
    const filtered = uiState.activeActorCode
      ? allHandbooks.filter(function (entry) { return entry.cluster_code === uiState.activeActorCode; })
      : allHandbooks;

    setText(
      "actor-handbooks-status",
      "표시 액터 핸드북: " + String(filtered.length) + " / 전체 " + String(allHandbooks.length) + "개"
    );
    clearChildren(grid);

    filtered.forEach(function (actorDoc) {
      const card = createElement("article", "actor-handbook-card");
      const head = createElement("div", "card-head");
      head.appendChild(createElement("span", "badge", actorDoc.id));
      head.appendChild(createElement("span", "chip chip-pass", "JWT: " + actorDoc.jwt_role));
      card.appendChild(head);
      card.appendChild(createElement("strong", "", actorDoc.label));
      card.appendChild(createElement("p", "table-footnote", actorDoc.role_summary));
      card.appendChild(
        createElement(
          "div",
          "actor-handbook-meta",
          "워크스페이스 " + actorDoc.workspace_path +
          " · 유즈케이스 " + String(actorDoc.use_case_count) + "건" +
          " · API " + String(actorDoc.api_route_count) + "건"
        )
      );

      const actions = createElement("div", "actor-handbook-actions");
      if (actorDoc.markdown) {
        const readBtn = createElement("button", "btn-primary-link", "액터 핸드북 읽기");
        readBtn.type = "button";
        readBtn.addEventListener("click", function () {
          openDocumentModal(allHandbooks, allHandbooks.indexOf(actorDoc));
        });
        actions.appendChild(readBtn);
      }
      actions.appendChild(createSafeExternalLink(actorDoc.github_url, "GitHub", "btn-ghost"));
      card.appendChild(actions);
      grid.appendChild(card);
    });
  }

  function renderSlicesGrid(onboarding) {
    const grid = document.getElementById("onboarding-slices-grid");
    if (!grid) {
      return;
    }
    const allSlices = Array.isArray(onboarding.slices) ? onboarding.slices : [];
    const activePersona = (onboarding.reader_personas || []).find(function (p) { return p.id === uiState.activePersonaId; });
    const queryLower = uiState.onboardingQuery.trim().toLowerCase();

    let filtered = allSlices.filter(function (slice) {
      if (activePersona && (activePersona.recommended_slices || []).indexOf(slice.id) === -1) {
        return false;
      }
      if (uiState.activeActorCode && (slice.actors || []).indexOf(uiState.activeActorCode) === -1) {
        return false;
      }
      if (uiState.activeViewpoint !== "all" && slice.viewpoint !== uiState.activeViewpoint) {
        return false;
      }
      if (!queryLower) {
        return true;
      }
      const haystack = [
        slice.id,
        slice.title,
        slice.summary,
        (slice.actors || []).join(" "),
        (slice.use_cases || []).join(" "),
        (slice.routes || []).join(" "),
        (slice.formal_checks || []).join(" "),
        (slice.code_files || []).map(function (c) { return c.path; }).join(" "),
      ].join(" ").toLowerCase();
      return haystack.indexOf(queryLower) !== -1;
    });

    if (activePersona) {
      const orderList = activePersona.recommended_slices || [];
      filtered = filtered.slice().sort(function (a, b) {
        return orderList.indexOf(a.id) - orderList.indexOf(b.id);
      });
    }

    setText("onboarding-match-status", "표시 슬라이스: " + String(filtered.length) + " / 전체 " + String(allSlices.length) + "개");
    clearChildren(grid);

    filtered.forEach(function (slice) {
      const card = createElement("article", "slice-card");
      const head = createElement("div", "card-head");
      head.appendChild(createElement("span", "badge", slice.id + " · " + slice.viewpoint));
      head.appendChild(createElement("span", "chip chip-pass", "액터: " + (slice.actors || []).join(", ")));
      card.appendChild(head);
      card.appendChild(createElement("h4", "", slice.title));
      card.appendChild(createElement("p", "", slice.summary));

      const flowSvg = buildFlowSvgElement(slice.flow_steps, slice.title + " 흐름도");
      if (flowSvg) {
        const flowWrap = createElement("div", "slice-flow-wrap");
        flowWrap.appendChild(flowSvg);
        card.appendChild(flowWrap);
      }

      const jumpDetails = createElement("details", "evidence-details");
      jumpDetails.appendChild(createElement("summary", "", "진입 코드 (" + String((slice.code_files || []).length) + "파일) · 유즈케이스 · 정형 검증 보기"));
      const jumpList = createElement("ul", "slice-jump-list");
      (slice.code_files || []).forEach(function (codeFile) {
        const li = document.createElement("li");
        li.appendChild(createSafeExternalLink(codeFile.github_url, codeFile.path, "inline-link"));
        jumpList.appendChild(li);
      });
      if ((slice.formal_checks || []).length > 0) {
        jumpList.appendChild(createElement("li", "", "정형 · 자동 게이트: " + slice.formal_checks.join(" · ")));
      }
      if ((slice.use_cases || []).length > 0) {
        jumpList.appendChild(createElement("li", "", "연결 유즈케이스: " + slice.use_cases.join(", ")));
      }
      jumpDetails.appendChild(jumpList);
      card.appendChild(jumpDetails);

      if (slice.verify_command) {
        appendCommandBar(card, slice.verify_command, "슬라이스 검증 명령");
      }

      const actions = createElement("div", "tag-row");
      if (slice.markdown) {
        const readBtn = createElement("button", "btn-primary-link", "웹에서 바로 읽기");
        readBtn.type = "button";
        readBtn.addEventListener("click", function () {
          openDocumentModal(allSlices, allSlices.indexOf(slice));
        });
        actions.appendChild(readBtn);
      }
      actions.appendChild(createSafeExternalLink(slice.github_url, slice.path, "btn-ghost"));
      card.appendChild(actions);
      grid.appendChild(card);
    });
  }

  function renderUseCases(dataset) {
    const tabsContainer = document.getElementById("use-case-tabs");
    const grid = document.getElementById("use-cases-grid");
    const allUseCases = dataset.use_cases || [];
    const categories = [{ id: "all", label: "전체 (" + allUseCases.length + ")" }].concat(dataset.use_case_categories || []);

    clearChildren(tabsContainer);
    categories.forEach(function (category) {
      const isActive = category.id === uiState.activeUseCaseCategory;
      const button = createElement("button", isActive ? "filter-tab is-active" : "filter-tab", category.label);
      button.type = "button";
      button.setAttribute("aria-pressed", isActive ? "true" : "false");
      button.addEventListener("click", function () {
        uiState.activeUseCaseCategory = category.id;
        renderUseCases(dataset);
      });
      tabsContainer.appendChild(button);
    });

    const queryLower = uiState.useCaseQuery.trim().toLowerCase();
    const filtered = allUseCases.filter(function (useCase) {
      if (uiState.activeUseCaseCategory !== "all" && useCase.category !== uiState.activeUseCaseCategory) {
        return false;
      }
      if (!queryLower) {
        return true;
      }
      const haystack = [
        useCase.id,
        useCase.actor,
        useCase.actor_id,
        useCase.title,
        useCase.primary_module,
        useCase.situation,
        (useCase.api_routes || []).join(" "),
      ].join(" ").toLowerCase();
      return haystack.indexOf(queryLower) !== -1;
    });

    setText("use-case-match-status", "일치 유즈케이스: " + String(filtered.length) + " / 전체 " + String(allUseCases.length) + "건");
    clearChildren(grid);

    filtered.forEach(function (useCase) {
      const card = createElement("article", "card");
      const head = createElement("div", "card-head");
      const actorPrefix = useCase.actor_id ? "[" + String(useCase.actor_id) + "] " : "";
      head.appendChild(createElement("span", "badge", useCase.id + " · " + actorPrefix + useCase.actor));
      head.appendChild(createElement("span", "chip chip-pass", useCase.status));
      card.appendChild(head);
      card.appendChild(createElement("h3", "", useCase.title));

      const moduleMeta = createElement("div", "tag-row");
      moduleMeta.appendChild(createElement("span", "chip chip-pass", "모듈: " + String(useCase.primary_module || "")));
      (useCase.api_routes || []).forEach(function (routeText) {
        moduleMeta.appendChild(createElement("span", "chip", "API: " + routeText));
      });
      card.appendChild(moduleMeta);
      card.appendChild(createElement("p", "", "상황: " + useCase.situation));
      card.appendChild(createElement("p", "", "결과: " + useCase.expected_outcome));

      const flowList = createElement("ol", "logic-flow-list");
      (useCase.logic_flow || []).forEach(function (step) {
        const stepItem = createElement("li", "logic-flow-step");
        const stepTop = createElement("div", "logic-flow-head");
        stepTop.appendChild(createElement("strong", "", String(step.step) + ". " + step.label));
        const lineSuffix = step.line_number ? " (L" + String(step.line_number) + ")" : "";
        const fileName = String(step.code_path || "").split("/").pop();
        stepTop.appendChild(createSafeExternalLink(step.github_url, fileName + " :: " + step.symbol_name + lineSuffix, "inline-link"));
        stepItem.appendChild(stepTop);
        stepItem.appendChild(createElement("div", "cmd-label", step.plain_explanation));
        flowList.appendChild(stepItem);
      });
      card.appendChild(flowList);

      if (useCase.verify_command) {
        appendCommandBar(card, useCase.verify_command, "이 상황 검증 명령");
      }
      card.appendChild(createSafeExternalLink(useCase.test_github_url, "검증 테스트: " + useCase.test_path, "inline-link"));
      grid.appendChild(card);
    });
  }

  function renderReferencesSection(dataset) {
    const summary = dataset.references_summary || {};
    const tbody = document.getElementById("references-tbody");
    clearChildren(tbody);
    (summary.official_docs || []).forEach(function (docItem) {
      const row = createElement("tr");
      row.appendChild(createElement("td", "", docItem.category));
      row.appendChild(createElement("td", "", docItem.title));
      row.appendChild(createElement("td", "", docItem.used_for));
      const linkCell = createElement("td");
      const linkLabel = docItem.local_snapshot ? docItem.local_snapshot : "references/README.md";
      linkCell.appendChild(createSafeExternalLink(docItem.snapshot_github_url, linkLabel, "inline-link"));
      row.appendChild(linkCell);
      tbody.appendChild(row);
    });

    const readmeLink = document.getElementById("references-readme-link");
    if (readmeLink && isAllowlistedExternalUrl(summary.references_readme_url)) {
      readmeLink.href = summary.references_readme_url;
    }

    const openBooksButton = document.getElementById("open-books-modal");
    if (openBooksButton && summary.books_markdown) {
      openBooksButton.addEventListener("click", function () {
        openDocumentModal([{
          title: "보유 도서 · 법령 · 국가건설기준 선별 목록",
          path: summary.books_doc_path,
          github_url: summary.books_github_url,
          markdown: summary.books_markdown,
        }], 0);
      });
    }
  }

  function renderControlLayers(dataset) {
    const grid = document.getElementById("layers-grid");
    clearChildren(grid);
    (dataset.control_layers || []).forEach(function (layer) {
      const card = createElement("article", "card");
      const head = createElement("div", "card-head");
      head.appendChild(createElement("span", "badge", layer.delivery_stage));
      const statusClass = String(layer.status || "").indexOf("완료") !== -1 ? "chip chip-pass" : "chip chip-warn";
      head.appendChild(createElement("span", statusClass, layer.status));
      card.appendChild(head);
      card.appendChild(createElement("h3", "", layer.title));
      card.appendChild(createElement("p", "", layer.summary));
      const tagRow = createElement("div", "tag-row");
      (layer.stack || []).forEach(function (stackName) {
        tagRow.appendChild(createElement("span", "chip", stackName));
      });
      card.appendChild(tagRow);
      card.appendChild(createSafeExternalLink(layer.github_url, "소스 경로: " + layer.source_path, "inline-link"));
      grid.appendChild(card);
    });
  }

  function renderExperiments(dataset) {
    const tabsContainer = document.getElementById("experiment-tabs");
    const grid = document.getElementById("experiments-grid");
    const experiments = dataset.experiments || [];
    const categories = [{ id: "all", label: "전체 (" + experiments.length + ")" }];
    const seen = {};
    experiments.forEach(function (exp) {
      if (!seen[exp.category]) {
        seen[exp.category] = true;
        categories.push({ id: exp.category, label: exp.category_label });
      }
    });

    clearChildren(tabsContainer);
    categories.forEach(function (category) {
      const isActive = category.id === uiState.activeExperimentCategory;
      const button = createElement("button", isActive ? "filter-tab is-active" : "filter-tab", category.label);
      button.type = "button";
      button.setAttribute("aria-pressed", isActive ? "true" : "false");
      button.addEventListener("click", function () {
        uiState.activeExperimentCategory = category.id;
        renderExperiments(dataset);
      });
      tabsContainer.appendChild(button);
    });

    clearChildren(grid);
    experiments
      .filter(function (exp) {
        return uiState.activeExperimentCategory === "all" || exp.category === uiState.activeExperimentCategory;
      })
      .forEach(function (exp) {
        const card = createElement("article", "card");
        const head = createElement("div", "card-head");
        head.appendChild(createElement("span", "badge", exp.category_label));
        head.appendChild(createElement("span", "chip chip-pass", exp.metrics_badge));
        card.appendChild(head);
        card.appendChild(createElement("h3", "", exp.title));
        card.appendChild(createElement("p", "", exp.summary));
        appendCommandBar(card, exp.command, "기본 실행 명령");
        if (exp.followup_command) {
          appendCommandBar(card, exp.followup_command, "세부 반증 명령");
        }
        if (exp.captured_output) {
          const details = createElement("details", "evidence-details");
          details.appendChild(createElement("summary", "", "실측 실행 로그 보기 (" + String(exp.captured_status || "PASS") + " · " + String(exp.captured_duration_millis || 0) + " ms)"));
          details.appendChild(createElement("pre", "evidence-pre", exp.captured_output));
          card.appendChild(details);
        }
        card.appendChild(createSafeExternalLink(exp.evidence_url, "근거 파일: " + exp.evidence_path, "inline-link"));
        grid.appendChild(card);
      });
  }

  function buildAnatomyCard(chapter, allChapters) {
    const card = createElement("article", "card");
    const head = createElement("div", "card-head");
    head.appendChild(createElement("span", "badge", "CHAPTER " + String(chapter.order).padStart(2, "0")));
    head.appendChild(createElement("span", chapter.part === "core" ? "chip chip-pass" : "chip chip-warn", chapter.part_label));
    card.appendChild(head);
    card.appendChild(createElement("h3", "", chapter.title));
    card.appendChild(createElement("p", "", chapter.summary));
    if (Array.isArray(chapter.headings) && chapter.headings.length > 0) {
      const headingList = createElement("ul", "learning-headings");
      chapter.headings.slice(0, 4).forEach(function (headingText) {
        headingList.appendChild(createElement("li", "", headingText));
      });
      card.appendChild(headingList);
    }
    const actions = createElement("div", "tag-row");
    const openButton = createElement("button", "btn-primary-link", "웹에서 바로 읽기");
    openButton.type = "button";
    openButton.addEventListener("click", function () {
      openDocumentModal(allChapters, allChapters.indexOf(chapter));
    });
    actions.appendChild(openButton);
    actions.appendChild(createSafeExternalLink(chapter.github_url, "GitHub 원문", "btn-ghost"));
    card.appendChild(actions);
    return card;
  }

  function renderAnatomyAndPillars(dataset) {
    const chapters = dataset.anatomy_chapters || [];
    const coreGrid = document.getElementById("anatomy-core-grid");
    const opsGrid = document.getElementById("anatomy-ops-grid");
    clearChildren(coreGrid);
    clearChildren(opsGrid);
    chapters.forEach(function (chapter) {
      if (chapter.part === "core") {
        coreGrid.appendChild(buildAnatomyCard(chapter, chapters));
      } else {
        opsGrid.appendChild(buildAnatomyCard(chapter, chapters));
      }
    });

    const pillarsGrid = document.getElementById("pillars-grid");
    const pillars = dataset.reference_pillars || [];
    const embeddedPillars = pillars.filter(function (pillar) { return Boolean(pillar.markdown); });
    clearChildren(pillarsGrid);
    pillars.forEach(function (pillar) {
      const card = createElement("article", "card");
      card.appendChild(createElement("span", "badge", pillar.badge));
      card.appendChild(createElement("h3", "", pillar.title));
      card.appendChild(createElement("p", "", pillar.summary));
      const actions = createElement("div", "tag-row");
      if (pillar.markdown) {
        const readButton = createElement("button", "btn-ghost", "모달로 읽기");
        readButton.type = "button";
        readButton.addEventListener("click", function () {
          const idx = embeddedPillars.indexOf(pillar);
          openDocumentModal(embeddedPillars, idx === -1 ? 0 : idx);
        });
        actions.appendChild(readButton);
      }
      actions.appendChild(createSafeExternalLink(pillar.github_url, pillar.path, "inline-link"));
      card.appendChild(actions);
      pillarsGrid.appendChild(card);
    });
  }

  function methodChipClass(httpMethod) {
    if (httpMethod === "GET") {
      return "chip chip-pass";
    }
    if (httpMethod === "DELETE") {
      return "chip chip-danger";
    }
    if (httpMethod === "PUT" || httpMethod === "PATCH") {
      return "chip chip-warn";
    }
    return "chip";
  }

  function renderOpenApiPills(operations) {
    const container = document.getElementById("openapi-method-pills");
    if (!container) {
      return;
    }
    clearChildren(container);
    const counts = {};
    (operations || []).forEach(function (op) {
      counts[op.method] = (counts[op.method] || 0) + 1;
    });
    const methodOrder = ["all", "GET", "POST", "PUT", "PATCH", "DELETE"];
    methodOrder.forEach(function (methodName) {
      if (methodName !== "all" && !counts[methodName]) {
        return;
      }
      const isActive = uiState.activeHttpMethod === methodName;
      const label = methodName === "all"
        ? "전체 (" + String((operations || []).length) + ")"
        : methodName + " (" + String(counts[methodName]) + ")";
      const button = createElement("button", isActive ? "pill active" : "pill", label);
      button.type = "button";
      button.setAttribute("aria-pressed", isActive ? "true" : "false");
      button.addEventListener("click", function () {
        uiState.activeHttpMethod = methodName;
        uiState.openapiPage = 0;
        renderOpenApiPills(operations);
        renderOpenApiTable();
      });
      container.appendChild(button);
    });
  }

  function renderOpenApiTable() {
    const tbody = document.getElementById("openapi-tbody");
    const statusNode = document.getElementById("openapi-status");
    if (!tbody || !statusNode || !uiState.dataset) {
      return;
    }
    const queryLower = uiState.openapiQuery.trim().toLowerCase();
    const allOps = Array.isArray(uiState.dataset.openapi_operations) ? uiState.dataset.openapi_operations : [];
    const filtered = allOps.filter(function (op) {
      if (uiState.activeHttpMethod !== "all" && op.method !== uiState.activeHttpMethod) {
        return false;
      }
      if (!queryLower) {
        return true;
      }
      return [op.method, op.path, op.tag, op.operation_id, op.auth_scope].join(" ").toLowerCase().indexOf(queryLower) !== -1;
    });

    const totalPages = Math.max(1, Math.ceil(filtered.length / TABLE_PAGE_SIZE));
    uiState.openapiPage = Math.max(0, Math.min(uiState.openapiPage, totalPages - 1));
    const pageItems = filtered.slice(uiState.openapiPage * TABLE_PAGE_SIZE, (uiState.openapiPage + 1) * TABLE_PAGE_SIZE);

    clearChildren(tbody);
    pageItems.forEach(function (op) {
      const row = document.createElement("tr");
      const methodCell = document.createElement("td");
      methodCell.appendChild(createElement("span", methodChipClass(op.method), op.method));
      row.appendChild(methodCell);
      const pathCell = document.createElement("td");
      pathCell.appendChild(createElement("code", "", op.path));
      row.appendChild(pathCell);
      row.appendChild(createElement("td", "", op.tag));
      row.appendChild(createElement("td", "", op.auth_scope));
      const opIdCell = document.createElement("td");
      opIdCell.appendChild(createElement("code", "", op.operation_id));
      row.appendChild(opIdCell);
      tbody.appendChild(row);
    });

    setText("oa-page-indicator", "페이지 " + String(uiState.openapiPage + 1) + " / " + String(totalPages));
    const prevBtn = document.getElementById("oa-prev-page");
    const nextBtn = document.getElementById("oa-next-page");
    if (prevBtn) {
      prevBtn.disabled = uiState.openapiPage <= 0;
    }
    if (nextBtn) {
      nextBtn.disabled = uiState.openapiPage >= totalPages - 1;
    }
    statusNode.textContent = "일치 엔드포인트: " + String(filtered.length) + " / 전체 " + String(allOps.length) + "건";
  }

  function renderPortsTable(dataset) {
    const tbody = document.getElementById("ports-tbody");
    clearChildren(tbody);
    const normalizedQuery = uiState.portsQuery.trim().toLowerCase();
    (dataset.port_contracts || [])
      .filter(function (portItem) {
        if (!normalizedQuery) {
          return true;
        }
        return [portItem.layer_label, portItem.name, portItem.summary, (portItem.methods || []).join(" ")].join(" ").toLowerCase().indexOf(normalizedQuery) !== -1;
      })
      .forEach(function (portItem) {
        const row = createElement("tr");
        row.appendChild(createElement("td", "", portItem.layer_label));
        const nameCell = createElement("td");
        nameCell.appendChild(createElement("code", "", portItem.name));
        row.appendChild(nameCell);
        const methodCell = createElement("td");
        methodCell.appendChild(createElement("code", "", (portItem.methods || []).join(", ")));
        row.appendChild(methodCell);
        row.appendChild(createElement("td", "", portItem.summary));
        const linkCell = createElement("td");
        linkCell.appendChild(createSafeExternalLink(portItem.github_url, "L" + String(portItem.line_number), "inline-link"));
        row.appendChild(linkCell);
        tbody.appendChild(row);
      });
  }

  function renderTechStack(dataset) {
    const tabsContainer = document.getElementById("tech-domain-tabs");
    const banner = document.getElementById("tech-summary-banner");
    const tbody = document.getElementById("tech-tbody");
    const domains = dataset.tech_domains || [];
    const allItems = dataset.tech_stack || [];

    const domainCounts = {};
    allItems.forEach(function (item) {
      domainCounts[item.domain] = (domainCounts[item.domain] || 0) + 1;
    });

    if (banner) {
      clearChildren(banner);
      banner.appendChild(createElement("strong", "", "기술 스택 4축 추적 정본 (docs/tech-stack/catalog.json): " + String(allItems.length) + "종 · " + String(domains.length) + "개 영역"));
      const chips = createElement("div", "verify-proof-chips");
      domains.forEach(function (domain) {
        chips.appendChild(createElement("span", "chip chip-pass", domain.title + ": " + String(domainCounts[domain.id] || 0)));
      });
      banner.appendChild(chips);
    }

    clearChildren(tabsContainer);
    const allTab = createElement("button", uiState.activeTechDomain === "all" ? "filter-tab is-active" : "filter-tab", "전체 (" + allItems.length + ")");
    allTab.type = "button";
    allTab.setAttribute("aria-pressed", uiState.activeTechDomain === "all" ? "true" : "false");
    allTab.addEventListener("click", function () {
      uiState.activeTechDomain = "all";
      uiState.techPage = 0;
      renderTechStack(dataset);
    });
    tabsContainer.appendChild(allTab);

    domains.forEach(function (domain) {
      const isActive = uiState.activeTechDomain === domain.id;
      const button = createElement("button", isActive ? "filter-tab is-active" : "filter-tab", domain.title + " (" + String(domainCounts[domain.id] || 0) + ")");
      button.type = "button";
      button.setAttribute("aria-pressed", isActive ? "true" : "false");
      button.addEventListener("click", function () {
        uiState.activeTechDomain = domain.id;
        uiState.techPage = 0;
        renderTechStack(dataset);
      });
      tabsContainer.appendChild(button);
    });

    const normalizedQuery = uiState.techQuery.trim().toLowerCase();
    const filteredItems = allItems.filter(function (item) {
      if (uiState.activeTechDomain !== "all" && item.domain !== uiState.activeTechDomain) {
        return false;
      }
      if (!normalizedQuery) {
        return true;
      }
      return [item.name, item.category, item.role, item.version, item.why, item.how, item.limit, item.primary_path].join(" ").toLowerCase().indexOf(normalizedQuery) !== -1;
    });

    const totalPages = Math.max(1, Math.ceil(filteredItems.length / TECH_PAGE_SIZE));
    uiState.techPage = Math.max(0, Math.min(uiState.techPage, totalPages - 1));
    const pageItems = filteredItems.slice(uiState.techPage * TECH_PAGE_SIZE, (uiState.techPage + 1) * TECH_PAGE_SIZE);

    clearChildren(tbody);
    pageItems.forEach(function (item) {
      const row = createElement("tr");
      const nameCell = createElement("td");
      nameCell.appendChild(createElement("strong", "", item.name));
      nameCell.appendChild(createElement("div", "table-footnote", item.version));
      if (item.domain_doc_url) {
        const docWrap = createElement("div", "table-footnote");
        docWrap.appendChild(createSafeExternalLink(item.domain_doc_url, "영역 상세 문서 ->", "inline-link"));
        nameCell.appendChild(docWrap);
      }
      row.appendChild(nameCell);

      const categoryCell = createElement("td");
      categoryCell.appendChild(createElement("span", "chip chip-pass", item.category));
      categoryCell.appendChild(createElement("div", "table-footnote", item.domain_title));
      row.appendChild(categoryCell);

      const detailCell = createElement("td");
      detailCell.appendChild(createElement("div", "", item.role));
      if (item.why || item.how || item.limit) {
        const axisBox = createElement("details", "tech-axis-details");
        axisBox.appendChild(createElement("summary", "table-footnote", "Why · How · Limit 보기"));
        const axisList = createElement("ul", "tech-axis-list");
        if (item.why) {
          const liWhy = document.createElement("li");
          liWhy.appendChild(createElement("strong", "", "왜(Why): "));
          liWhy.appendChild(document.createTextNode(item.why));
          axisList.appendChild(liWhy);
        }
        if (item.how) {
          const liHow = document.createElement("li");
          liHow.appendChild(createElement("strong", "", "어떻게(How): "));
          liHow.appendChild(document.createTextNode(item.how));
          axisList.appendChild(liHow);
        }
        if (item.limit) {
          const liLimit = document.createElement("li");
          liLimit.appendChild(createElement("strong", "", "한계(Limit): "));
          liLimit.appendChild(document.createTextNode(item.limit));
          axisList.appendChild(liLimit);
        }
        axisBox.appendChild(axisList);
        detailCell.appendChild(axisBox);
      }
      row.appendChild(detailCell);

      const pathCell = createElement("td");
      const usedInList = Array.isArray(item.used_in) && item.used_in.length > 0 ? item.used_in : null;
      if (usedInList) {
        usedInList.slice(0, 3).forEach(function (usage) {
          const line = createElement("div", "table-footnote");
          line.appendChild(createSafeExternalLink(usage.github_url, usage.path, "inline-link"));
          pathCell.appendChild(line);
        });
        if (usedInList.length > 3) {
          pathCell.appendChild(createElement("div", "table-footnote", "외 " + String(usedInList.length - 3) + "개 파일"));
        }
      } else {
        pathCell.appendChild(createSafeExternalLink(item.primary_github_url, item.primary_path, "inline-link"));
      }
      row.appendChild(pathCell);
      tbody.appendChild(row);
    });

    setText("tech-page-info", "총 " + String(filteredItems.length) + "항목 · " + String(uiState.techPage + 1) + " / " + String(totalPages) + " 페이지");
    const prevButton = document.getElementById("tech-prev");
    const nextButton = document.getElementById("tech-next");
    if (prevButton) {
      prevButton.disabled = uiState.techPage <= 0;
    }
    if (nextButton) {
      nextButton.disabled = uiState.techPage >= totalPages - 1;
    }
  }

  function hydrateSummaryCounts(dataset) {
    const counts = dataset.counts || {};
    const verify = dataset.verification_summary || {};
    const slices = (dataset.onboarding && dataset.onboarding.slices) || [];

    setText("nav-onboarding", counts.onboarding_slices);
    setText("nav-use-cases", counts.use_cases);
    setText("nav-experiments", counts.experiments);
    setText("nav-anatomy", counts.anatomy_chapters);
    setText("nav-openapi", counts.openapi_paths);
    setText("nav-tech", counts.tech_stack_total);
    setText("hero-openapi-paths", counts.openapi_paths);
    setText("hero-openapi-ops", counts.openapi_operations);
    setText("hero-tech-count", counts.tech_stack_total);
    setText("kpi-use-cases", counts.use_cases);
    setText("kpi-domain-files", counts.domain_python_files);
    setText("kpi-coverage", String(verify.coverage_combined_percent || 0) + "%");
    setText("kpi-openapi-paths", counts.openapi_paths);
    setText("kpi-openapi-ops", counts.openapi_operations);
    setText("kpi-ports", counts.port_contracts);
    setText("kpi-tech-count", counts.tech_stack_total);
    setText("kpi-anatomy-count", counts.anatomy_chapters);
    setText("heading-onboarding-slices", slices.length);
    setText("onboarding-pill-all", slices.length);
    setText("onboarding-pill-business", slices.filter(function (s) { return s.viewpoint === "business"; }).length);
    setText("onboarding-pill-runtime", slices.filter(function (s) { return s.viewpoint === "runtime_data"; }).length);
    setText("onboarding-pill-ops", slices.filter(function (s) { return s.viewpoint === "operations_cicd"; }).length);
    setText("onboarding-pill-policy", slices.filter(function (s) { return s.viewpoint === "cross_cutting_policies"; }).length);
    setText("openapi-total-paths", counts.openapi_paths);
    setText("openapi-total-ops", counts.openapi_operations);
    setText("ports-total-count", counts.port_contracts);
    setText("tech-total-count", counts.tech_stack_total);
    setText("tech-domain-count", counts.tech_domains);

    setText("verify-status", verify.overall_status || "PENDING");
    setText("verify-tests", String(verify.tests_passed || 0) + " / " + String(verify.tests_total || 0));
    setText("verify-coverage", String(verify.coverage_line_percent || 0) + "% / " + String(verify.coverage_branch_percent || 0) + "%");
    setText("verify-ruff", verify.ruff_violations !== undefined ? verify.ruff_violations : 0);
    setText("verify-gitleaks", verify.gitleaks_findings !== undefined ? verify.gitleaks_findings : 0);
    setText("verify-header-rc", verify.source_header_exit_code !== undefined ? verify.source_header_exit_code : 0);

    const verifyDocLink = document.getElementById("verify-doc-link");
    if (verifyDocLink && isAllowlistedExternalUrl(verify.verification_doc_url)) {
      verifyDocLink.href = verify.verification_doc_url;
    }

    setText(
      "footer-meta",
      "검증 판정: " + String(verify.overall_status || "PASS") +
      " · 단위 테스트 " + String(verify.tests_passed || 0) + "/" + String(verify.tests_total || 0) +
      " · 커버리지 " + String(verify.coverage_combined_percent || 0) + "%" +
      " · 피트니스 " + String(counts.fitness_functions || 0) + "종 · 카오스 " + String(counts.chaos_experiments || 0) + "종"
    );
  }

  function bindDialogBackdropClose(dialogElement) {
    if (!dialogElement) {
      return;
    }
    dialogElement.addEventListener("click", function (event) {
      if (event.target !== dialogElement || (event.clientX === 0 && event.clientY === 0)) {
        return;
      }
      const rect = dialogElement.getBoundingClientRect();
      const clickedOutside =
        event.clientX < rect.left ||
        event.clientX > rect.right ||
        event.clientY < rect.top ||
        event.clientY > rect.bottom;
      if (clickedOutside) {
        dialogElement.close();
      }
    });
  }

  function bindGlobalControls(dataset) {
    const themeToggle = document.getElementById("theme-toggle");
    if (themeToggle) {
      themeToggle.addEventListener("click", function () {
        const currentTheme = document.documentElement.getAttribute("data-theme") || "dark";
        const nextTheme = currentTheme === "dark" ? "light" : "dark";
        document.documentElement.setAttribute("data-theme", nextTheme);
        themeToggle.textContent = nextTheme === "dark" ? "라이트 모드" : "다크 모드";
      });
    }

    const resetOnboardingBtn = document.getElementById("onboarding-reset-filters");
    if (resetOnboardingBtn) {
      resetOnboardingBtn.addEventListener("click", function () {
        uiState.activePersonaId = null;
        uiState.activeActorCode = null;
        uiState.activeViewpoint = "all";
        uiState.onboardingQuery = "";
        const searchInput = document.getElementById("onboarding-search");
        if (searchInput) {
          searchInput.value = "";
        }
        syncViewpointPillStates();
        renderOnboardingHub(dataset.onboarding);
      });
    }

    const pillsRoot = document.getElementById("onboarding-viewpoint-pills");
    if (pillsRoot) {
      pillsRoot.querySelectorAll(".pill").forEach(function (button) {
        button.addEventListener("click", function () {
          uiState.activeViewpoint = button.getAttribute("data-viewpoint") || "all";
          uiState.activePersonaId = null;
          uiState.activeActorCode = null;
          syncViewpointPillStates();
          renderOnboardingHub(dataset.onboarding);
        });
      });
    }

    const onboardingSearch = document.getElementById("onboarding-search");
    if (onboardingSearch) {
      onboardingSearch.addEventListener("input", function () {
        uiState.onboardingQuery = onboardingSearch.value;
        renderSlicesGrid(dataset.onboarding);
      });
    }

    const useCaseSearch = document.getElementById("use-case-search");
    if (useCaseSearch) {
      useCaseSearch.addEventListener("input", function () {
        uiState.useCaseQuery = useCaseSearch.value;
        renderUseCases(dataset);
      });
    }

    const openapiSearch = document.getElementById("openapi-search");
    if (openapiSearch) {
      openapiSearch.addEventListener("input", function () {
        uiState.openapiQuery = openapiSearch.value;
        uiState.openapiPage = 0;
        renderOpenApiTable();
      });
    }

    const oaPrev = document.getElementById("oa-prev-page");
    const oaNext = document.getElementById("oa-next-page");
    if (oaPrev) {
      oaPrev.addEventListener("click", function () {
        uiState.openapiPage = Math.max(0, uiState.openapiPage - 1);
        renderOpenApiTable();
      });
    }
    if (oaNext) {
      oaNext.addEventListener("click", function () {
        uiState.openapiPage += 1;
        renderOpenApiTable();
      });
    }

    const portsSearch = document.getElementById("ports-search");
    if (portsSearch) {
      portsSearch.addEventListener("input", function () {
        uiState.portsQuery = portsSearch.value;
        renderPortsTable(dataset);
      });
    }

    const techSearch = document.getElementById("tech-search");
    if (techSearch) {
      techSearch.addEventListener("input", function () {
        uiState.techQuery = techSearch.value;
        uiState.techPage = 0;
        renderTechStack(dataset);
      });
    }

    const techPrev = document.getElementById("tech-prev");
    const techNext = document.getElementById("tech-next");
    if (techPrev) {
      techPrev.addEventListener("click", function () {
        uiState.techPage = Math.max(0, uiState.techPage - 1);
        renderTechStack(dataset);
      });
    }
    if (techNext) {
      techNext.addEventListener("click", function () {
        uiState.techPage += 1;
        renderTechStack(dataset);
      });
    }

    const actorsIndexBtn = document.getElementById("open-actors-index-btn");
    if (actorsIndexBtn) {
      actorsIndexBtn.addEventListener("click", function () {
        const doc = findReadableDocumentByPath("docs/specs/actors/README.md");
        if (doc) {
          openDocumentModal([doc], 0);
        }
      });
    }

    const blueprintBtn = document.getElementById("open-blueprint-reader-btn");
    if (blueprintBtn) {
      blueprintBtn.addEventListener("click", function () {
        const doc = findReadableDocumentByPath("docs/anatomy/00_full_dependency_blueprint.md");
        if (doc) {
          openDocumentModal([doc], 0);
        }
      });
    }

    const inventoryBtn = document.getElementById("open-parity-inventory-btn");
    if (inventoryBtn) {
      inventoryBtn.addEventListener("click", function () {
        const doc = findReadableDocumentByPath("docs/reference/SETTLEBOOK_PARITY_INVENTORY.md");
        if (doc) {
          openDocumentModal([doc], 0);
        }
      });
    }

    const dialog = document.getElementById("doc-reader-dialog");
    const closeButton = document.getElementById("doc-reader-close");
    const prevChapter = document.getElementById("doc-reader-prev");
    const nextChapter = document.getElementById("doc-reader-next");
    if (closeButton && dialog) {
      closeButton.addEventListener("click", function () { dialog.close(); });
    }
    if (prevChapter) {
      prevChapter.addEventListener("click", function () {
        if (uiState.modalIndex > 0) {
          uiState.modalIndex -= 1;
          renderModalEntry();
        }
      });
    }
    if (nextChapter) {
      nextChapter.addEventListener("click", function () {
        if (uiState.modalIndex < uiState.modalEntries.length - 1) {
          uiState.modalIndex += 1;
          renderModalEntry();
        }
      });
    }
    bindDialogBackdropClose(dialog);
  }

  function renderAll(dataset) {
    uiState.dataset = dataset;
    hydrateSummaryCounts(dataset);
    renderOnboardingHub(dataset.onboarding);
    renderUseCases(dataset);
    renderExperiments(dataset);
    renderReferencesSection(dataset);
    renderControlLayers(dataset);
    renderAnatomyAndPillars(dataset);
    renderOpenApiPills(dataset.openapi_operations);
    renderOpenApiTable();
    renderPortsTable(dataset);
    renderTechStack(dataset);
    bindGlobalControls(dataset);
  }

  function boot() {
    if (window.BASISBOOK_SHOWCASE_DATA) {
      renderAll(window.BASISBOOK_SHOWCASE_DATA);
      return;
    }
    fetch("./data.json")
      .then(function (response) { return response.json(); })
      .then(function (payload) { renderAll(payload); })
      .catch(function () {
        setText("verify-status", "DATA_ERROR");
      });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();
