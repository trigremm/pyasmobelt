# asmobelt.mk - Asmobelt CLI commands
ASMOBELT_TARGET_DIR ?= .
ASMOBELT_PROMPT_OUTPUT ?= prompt.txt

.PHONY: add-path-comment concat-py-files
.PHONY: asmobelt-format asmobelt-uuid git-branch-all git-branch-off git-cleanup git-cleanup-all git-pull-all
.PHONY: GPA GBA GBO GCA
.PHONY: docker-builder-prune docker-container-prune docker-image-prune docker-size docker-stop-all docker-system-prune

add-path-comment:
	asmobelt add-path-comment -d $(ASMOBELT_TARGET_DIR) || true

concat-py-files:
	asmobelt concat-py-files -p $(ASMOBELT_TARGET_DIR) -o $(ASMOBELT_PROMPT_OUTPUT) || true

asmobelt-format:
	asmobelt format

asmobelt-uuid:
	asmobelt uuid

git-pull-all:
	asmobelt git-pull-all -d $(ASMOBELT_TARGET_DIR) $(if $(jobs),-j $(jobs)) $(if $(sequential),--sequential)

git-branch-all:
	asmobelt git-branch-all -d $(ASMOBELT_TARGET_DIR)

git-branch-off:
	asmobelt git-branch-off -d $(ASMOBELT_TARGET_DIR)

git-cleanup:
	asmobelt git-cleanup -d $(ASMOBELT_TARGET_DIR) $(if $(confirm),--confirm) $(if $(force),--force)

git-cleanup-all:
	asmobelt git-cleanup-all -d $(ASMOBELT_TARGET_DIR) $(if $(confirm),--confirm) $(if $(force),--force)

# Short aliases
GPA: git-pull-all
GBA: git-branch-all
GBO: git-branch-off
GCA: git-cleanup-all

# Destructive docker targets need CONFIRM=1 (asmobelt itself refuses without --confirm):
#   make docker-stop-all CONFIRM=1
docker-builder-prune:
	asmobelt docker-builder-prune

docker-container-prune:
	asmobelt docker-container-prune $(if $(CONFIRM),--confirm)

docker-image-prune:
	asmobelt docker-image-prune

docker-size:
	asmobelt docker-size

docker-stop-all:
	asmobelt docker-stop-all $(if $(CONFIRM),--confirm)

docker-system-prune:
	asmobelt docker-system-prune $(if $(CONFIRM),--confirm)
