// ---
// title: docs.app
// description: 'basisbook 정적 온보딩·학습 허브 순수 DOM 렌더러 · 계층/실험/AST 포트/기술스택 탐색기 · 안전 마크다운 모달 리더'
// authors: [coralstay, ai-antigravity]
// license: Apache-2.0
// status: draft
// created_date: '2026-12-28'
// updated_date: '2027-01-01'
// ---
// [왜] 원시 HTML 문자열 주입이나 동적 코드 평가 없이 순수 DOM 생성 API만으로
//   12개 제어 계층, 반증 실험, 해부 학습 장 모달, AST 포트 계약, 기술 스택 탐색기를 안전하게 렌더링한다.
// [동작] 입력: window.BASISBOOK_SHOWCASE_DATA (또는 로컬 ./data.json 폴백) ->
//   처리: 허용 오리진 URL 검증, 순수 DOM 노드 조립, 필터·검색·페이지네이션, 안전 마크다운 모달 파서 바인딩 ->
//   출력: docs/index.html 각 섹션과 doc-reader-dialog 모달 갱신.
// [확인] node --check docs/app.js, python3 -B scripts/build_site.py --check --strict --json, scripts/test_showcase_site.py.
// [한계] 오프라인 정적 JSON 데이터만 읽으며 실시간 백엔드 호출은 수행하지 않는다.

(function () {
  "use strict";

  const SAFE_GITHUB_PREFIX = "https://github.com/coralstay/basisbook/";
  const SAFE_DIAGRAM_SVG_PATTERN = /^diagrams\/mmd-[0-9a-f]{16}\.svg$/;
  const TECH_PAGE_SIZE = 10;

  const uiState = {
    dataset: null,
    activeUseCaseCategory: "all",
    activeExperimentCategory: "all",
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

  function resolveRelativeRepoPath(baseDocPath, targetHref) {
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
    for (let index = 0; index < combinedSegments.length; index += 1) {
      const segment = combinedSegments[index];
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
    return SAFE_GITHUB_PREFIX + "blob/main/" + normalizedSegments.join("/") + fragmentPart;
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
        navigator.clipboard.writeText(commandText).then(markCopied, markCopied);
      } else {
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
    const tokenPattern = /\[([^\]]+)\]\(([^)\s]+)\)|`([^`]+)`|\*\*([^*]+)\*\*/g;
    let cursor = 0;
    let match = tokenPattern.exec(rawText);
    while (match !== null) {
      if (match.index > cursor) {
        parentNode.appendChild(document.createTextNode(rawText.slice(cursor, match.index)));
      }
      if (match[1] !== undefined && match[2] !== undefined) {
        const resolvedUrl = isAllowlistedExternalUrl(match[2])
          ? match[2]
          : resolveRelativeRepoPath(baseDocPath, match[2]);
        if (resolvedUrl) {
          parentNode.appendChild(createSafeExternalLink(resolvedUrl, match[1], "inline-link"));
        } else {
          parentNode.appendChild(document.createTextNode(match[1]));
        }
      } else if (match[3] !== undefined) {
        parentNode.appendChild(createElement("code", "", match[3]));
      } else if (match[4] !== undefined) {
        parentNode.appendChild(createElement("strong", "", match[4]));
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
            caption.appendChild(
              createElement("span", "", "다이어그램을 클릭하면 새 탭에서 고해상도 벡터(SVG) 원본으로 확대할 수 있습니다.")
            );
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
      if (trimmed.indexOf("### ") === 0) {
        const heading = createElement("h3");
        appendInlineMarkdown(heading, trimmed.slice(4), baseDocPath);
        container.appendChild(heading);
        index += 1;
        continue;
      }
      if (trimmed.indexOf("## ") === 0) {
        const heading = createElement("h2");
        appendInlineMarkdown(heading, trimmed.slice(3), baseDocPath);
        container.appendChild(heading);
        index += 1;
        continue;
      }
      if (trimmed.indexOf("# ") === 0) {
        const heading = createElement("h1");
        appendInlineMarkdown(heading, trimmed.slice(2), baseDocPath);
        container.appendChild(heading);
        index += 1;
        continue;
      }
      if (trimmed.indexOf("> ") === 0) {
        const quote = createElement("blockquote");
        appendInlineMarkdown(quote, trimmed.slice(2), baseDocPath);
        container.appendChild(quote);
        index += 1;
        continue;
      }
      if (trimmed.indexOf("- ") === 0) {
        const listElement = createElement("ul");
        while (index < lines.length && lines[index].trim().indexOf("- ") === 0) {
          const itemElement = createElement("li");
          appendInlineMarkdown(itemElement, lines[index].trim().slice(2), baseDocPath);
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
    if (!dialog) {
      return;
    }
    uiState.modalEntries = entries;
    uiState.modalIndex = Math.max(0, Math.min(startIndex, entries.length - 1));
    renderModalEntry();
    if (typeof dialog.showModal === "function" && !dialog.open) {
      dialog.showModal();
    }
  }

  function renderUseCases(dataset) {
    const tabsContainer = document.getElementById("use-case-tabs");
    const grid = document.getElementById("use-cases-grid");
    const allUseCases = dataset.use_cases || [];
    const categories = [{ id: "all", label: "전체 (" + allUseCases.length + ")" }].concat(
      dataset.use_case_categories || []
    );

    clearChildren(tabsContainer);
    categories.forEach(function (category) {
      const button = createElement(
        "button",
        category.id === uiState.activeUseCaseCategory ? "filter-tab is-active" : "filter-tab",
        category.label
      );
      button.type = "button";
      button.addEventListener("click", function () {
        uiState.activeUseCaseCategory = category.id;
        renderUseCases(dataset);
      });
      tabsContainer.appendChild(button);
    });

    clearChildren(grid);
    allUseCases
      .filter(function (useCase) {
        return uiState.activeUseCaseCategory === "all" || useCase.category === uiState.activeUseCaseCategory;
      })
      .forEach(function (useCase) {
        const card = createElement("article", "card");
        const head = createElement("div", "card-head");
        const actorPrefix = useCase.actor_id ? "[" + String(useCase.actor_id) + "] " : "";
        head.appendChild(createElement("span", "badge", useCase.id + " · " + actorPrefix + useCase.actor));
        const statusClass = String(useCase.status || "").indexOf("완료") !== -1 ? "chip chip-pass" : "chip chip-warn";
        head.appendChild(createElement("span", statusClass, useCase.status));
        card.appendChild(head);
        card.appendChild(createElement("h3", "", useCase.title));
        const moduleMeta = createElement("div", "tag-row");
        if (useCase.implementation_state === "IMPLEMENTED") {
          moduleMeta.appendChild(createElement("span", "chip chip-pass", "모듈: " + String(useCase.primary_module || "")));
        } else {
          moduleMeta.appendChild(createElement("span", "chip chip-warn", "목표 모듈: " + String(useCase.target_module || "")));
          moduleMeta.appendChild(createElement("span", "chip", "확장 기점: " + String(useCase.primary_module || "")));
        }
        (useCase.api_routes || []).forEach(function (routeText) {
          moduleMeta.appendChild(createElement("span", "chip", "API: " + routeText));
        });
        (useCase.target_api_routes || []).forEach(function (routeText) {
          moduleMeta.appendChild(createElement("span", "chip", "예정 API: " + routeText));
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
          stepTop.appendChild(
            createSafeExternalLink(
              step.github_url,
              fileName + " :: " + step.symbol_name + lineSuffix,
              "inline-link"
            )
          );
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
        openDocumentModal(
          [
            {
              title: "보유 도서 · 법령 · 국가건설기준 선별 목록",
              path: summary.books_doc_path,
              github_url: summary.books_github_url,
              markdown: summary.books_markdown,
            },
          ],
          0
        );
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
    const seenCategories = {};
    experiments.forEach(function (experiment) {
      if (!seenCategories[experiment.category]) {
        seenCategories[experiment.category] = true;
        categories.push({ id: experiment.category, label: experiment.category_label });
      }
    });

    clearChildren(tabsContainer);
    categories.forEach(function (category) {
      const button = createElement(
        "button",
        category.id === uiState.activeExperimentCategory ? "filter-tab is-active" : "filter-tab",
        category.label
      );
      button.type = "button";
      button.addEventListener("click", function () {
        uiState.activeExperimentCategory = category.id;
        renderExperiments(dataset);
      });
      tabsContainer.appendChild(button);
    });

    clearChildren(grid);
    experiments
      .filter(function (experiment) {
        return uiState.activeExperimentCategory === "all" || experiment.category === uiState.activeExperimentCategory;
      })
      .forEach(function (experiment) {
        const card = createElement("article", "card");
        const head = createElement("div", "card-head");
        head.appendChild(createElement("span", "badge", experiment.category_label));
        head.appendChild(createElement("span", "chip chip-pass", experiment.metrics_badge));
        card.appendChild(head);
        card.appendChild(createElement("h3", "", experiment.title));
        card.appendChild(createElement("p", "", experiment.summary));
        appendCommandBar(card, experiment.command, "기본 실행 명령");
        if (experiment.followup_command) {
          appendCommandBar(card, experiment.followup_command, "세부 반증 명령");
        }
        if (experiment.captured_output) {
          const details = createElement("details", "evidence-details");
          const summaryLabel =
            "실측 실행 로그 보기 (" +
            String(experiment.captured_status || "PASS") +
            " · " +
            String(experiment.captured_duration_millis || 0) +
            " ms)";
          details.appendChild(createElement("summary", "", summaryLabel));
          details.appendChild(createElement("pre", "evidence-pre", experiment.captured_output));
          card.appendChild(details);
        }
        card.appendChild(createSafeExternalLink(experiment.evidence_url, "근거 파일: " + experiment.evidence_path, "inline-link"));
        grid.appendChild(card);
      });
  }

  function renderAnatomyAndPillars(dataset) {
    const anatomyGrid = document.getElementById("anatomy-grid");
    const chapters = dataset.anatomy_chapters || [];
    clearChildren(anatomyGrid);
    chapters.forEach(function (chapter, chapterIndex) {
      const card = createElement("article", "card");
      card.appendChild(createElement("span", "badge", chapter.part_label));
      card.appendChild(createElement("h3", "", chapter.title));
      card.appendChild(createElement("p", "", chapter.summary));
      const actions = createElement("div", "tag-row");
      const openButton = createElement("button", "btn-ghost", "이 페이지에서 읽기");
      openButton.type = "button";
      openButton.addEventListener("click", function () {
        openDocumentModal(chapters, chapterIndex);
      });
      actions.appendChild(openButton);
      actions.appendChild(createSafeExternalLink(chapter.github_url, "원문 마크다운", "btn-ghost"));
      card.appendChild(actions);
      anatomyGrid.appendChild(card);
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

  function renderPortsTable(dataset) {
    const tbody = document.getElementById("ports-tbody");
    clearChildren(tbody);
    const normalizedQuery = uiState.portsQuery.trim().toLowerCase();
    (dataset.port_contracts || [])
      .filter(function (portItem) {
        if (!normalizedQuery) {
          return true;
        }
        const haystack = [portItem.layer_label, portItem.name, portItem.summary, (portItem.methods || []).join(" ")]
          .join(" ")
          .toLowerCase();
        return haystack.indexOf(normalizedQuery) !== -1;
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
    const tbody = document.getElementById("tech-tbody");
    const domains = dataset.tech_domains || [];
    const allItems = dataset.tech_stack || [];

    clearChildren(tabsContainer);
    const allTab = createElement("button", uiState.activeTechDomain === "all" ? "filter-tab is-active" : "filter-tab", "전체 (" + allItems.length + ")");
    allTab.type = "button";
    allTab.addEventListener("click", function () {
      uiState.activeTechDomain = "all";
      uiState.techPage = 0;
      renderTechStack(dataset);
    });
    tabsContainer.appendChild(allTab);

    domains.forEach(function (domain) {
      const button = createElement("button", uiState.activeTechDomain === domain.id ? "filter-tab is-active" : "filter-tab", domain.title);
      button.type = "button";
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
      const haystack = [item.name, item.category, item.role, item.version, item.primary_path].join(" ").toLowerCase();
      return haystack.indexOf(normalizedQuery) !== -1;
    });

    const totalPages = Math.max(1, Math.ceil(filteredItems.length / TECH_PAGE_SIZE));
    uiState.techPage = Math.max(0, Math.min(uiState.techPage, totalPages - 1));
    const sliceStart = uiState.techPage * TECH_PAGE_SIZE;
    const pageItems = filteredItems.slice(sliceStart, sliceStart + TECH_PAGE_SIZE);

    clearChildren(tbody);
    pageItems.forEach(function (item) {
      const row = createElement("tr");
      row.appendChild(createElement("td", "", item.domain_title));
      row.appendChild(createElement("td", "", item.name));
      const versionCell = createElement("td");
      versionCell.appendChild(createElement("code", "", item.version));
      row.appendChild(versionCell);
      row.appendChild(createElement("td", "", item.role));
      const pathCell = createElement("td");
      pathCell.appendChild(createSafeExternalLink(item.primary_github_url, item.primary_path, "inline-link"));
      row.appendChild(pathCell);
      tbody.appendChild(row);
    });

    setText(
      "tech-page-info",
      "총 " + String(filteredItems.length) + "항목 · " + String(uiState.techPage + 1) + " / " + String(totalPages) + " 페이지"
    );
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
    setText("nav-use-cases", counts.use_cases);
    setText("nav-layers", counts.control_layers);
    setText("nav-experiments", counts.experiments);
    setText("nav-anatomy", counts.anatomy_chapters);
    setText("nav-ports", counts.port_contracts);
    setText("nav-tech", counts.tech_stack_total);
    setText("nav-references", counts.references_official_docs);
    setText("kpi-use-cases", counts.use_cases);
    setText("kpi-layers", counts.control_layers);
    setText("kpi-ports", counts.port_contracts);
    setText("kpi-domain-files", counts.domain_python_files);
    setText("kpi-tech-count", counts.tech_stack_total);
    setText("kpi-anatomy-count", counts.anatomy_chapters);
    setText("ports-total-count", counts.port_contracts);
    setText("tech-total-count", counts.tech_stack_total);
    setText("tech-domain-count", counts.tech_domains);

    const verify = dataset.verification_summary || {};
    setText("verify-status", verify.overall_status || "PENDING");
    setText("verify-tests", String(verify.tests_passed || 0) + " / " + String(verify.tests_total || 0));
    setText("verify-ruff", verify.ruff_violations !== undefined ? verify.ruff_violations : 0);
    setText("verify-gitleaks", verify.gitleaks_findings !== undefined ? verify.gitleaks_findings : 0);
    setText("verify-header-rc", verify.source_header_exit_code !== undefined ? verify.source_header_exit_code : 0);
    const verifyDocLink = document.getElementById("verify-doc-link");
    if (verifyDocLink && isAllowlistedExternalUrl(verify.verification_doc_url)) {
      verifyDocLink.href = verify.verification_doc_url;
    }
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

    const dialog = document.getElementById("doc-reader-dialog");
    const closeButton = document.getElementById("doc-reader-close");
    const prevChapter = document.getElementById("doc-reader-prev");
    const nextChapter = document.getElementById("doc-reader-next");
    if (closeButton && dialog) {
      closeButton.addEventListener("click", function () {
        if (dialog.open) {
          dialog.close();
        }
      });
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
  }

  function bootApplication(dataset) {
    uiState.dataset = dataset;
    hydrateSummaryCounts(dataset);
    renderUseCases(dataset);
    renderControlLayers(dataset);
    renderExperiments(dataset);
    renderReferencesSection(dataset);
    renderAnatomyAndPillars(dataset);
    renderPortsTable(dataset);
    renderTechStack(dataset);
    bindGlobalControls(dataset);
  }

  if (window.BASISBOOK_SHOWCASE_DATA) {
    bootApplication(window.BASISBOOK_SHOWCASE_DATA);
  } else {
    fetch("./data.json")
      .then(function (response) { return response.json(); })
      .then(bootApplication)
      .catch(function () {
        // Offline fallback when opened without data.js.
      });
  }
})();
