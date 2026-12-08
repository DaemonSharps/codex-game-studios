# Source-build association fixture

`SourceBuild.uproject` demonstrates an `EngineAssociation` GUID. Without the
machine-local mapping or another project document, report the engine version as
unknown; do not guess from the GUID. The GUID is not evidence that an editor is
currently installed.
