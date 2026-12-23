PYTHON ?= python3
SKILL := skills/my-agent-is-schizophrenic

.PHONY: validate test package eval clean

validate: ## Check the skill's frontmatter, links and manifests
	$(PYTHON) scripts/validate_skill.py

test: ## Test the graders against a healthy and a relapsed reference solution
	$(PYTHON) -m unittest discover -s tests -v

package: ## Build dist/my-agent-is-schizophrenic.skill
	$(PYTHON) scripts/package_skill.py

eval: ## Run the trials with Claude Code (real, billed model calls)
	claude plugin eval $(SKILL)

clean:
	rm -rf dist
