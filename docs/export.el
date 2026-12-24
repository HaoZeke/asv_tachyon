;;; export.el --- Export the manual from Org -*- lexical-binding: t; -*-

(let* ((docs (file-name-directory (or load-file-name buffer-file-name)))
       (script (expand-file-name "export.py" docs)))
  (unless (zerop (call-process "uv" nil t t "run" "--script" script))
    (error "Manual export failed")))
