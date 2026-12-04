# 11. Bản đồ phạm vi và việc cần duy trì

Tài liệu này là bản đồ implementation hiện hữu, không phải backlog feature đã được ưu tiên.

| Khu vực | Module nguồn | Test liên quan |
|---|---|---|
| Package/config/startup | `pyproject.toml`, `constants.py`, `main.py`, `cli.py`, `desktop.py` | `test_build_config.py`, `test_desktop.py` |
| Profile/data migration | `profiles_store.py`, `memory.py` | `test_profiles_store.py`, `test_memory.py` |
| Conversation/Live relay | `live_session.py`, `retry.py` | `test_live_session_routing.py`, `test_retry.py` |
| Tutor prompt/tool/scenarios | `tutor_instructions.py`, `tutor_tools.py`, `scenarios/` | `test_tutor_tools.py`, `test_build_config.py` |
| Quiz/review | `quizzes.py`, `routes_api.py`, UI quiz scripts | `test_quizzes.py`, `test_routes_api.py` |
| Voice enrollment | `speech_detection/`, API routes | `test_speech_detection.py`, `test_routes_api.py` |
| Backup/import/export | `backup.py`, `profiles_store.py`, `memory.py` | `test_profile_backup.py` |
| Stats/milestones | `stats.py`, `memory.py`, `quizzes.py` | Có thể kiểm thử qua `test_routes_api.py`; kiểm tra coverage trước khi thay đổi |
| Langfuse | `observability.py` | `test_observability.py` |
| UI/API | `routes_pages.py`, `routes_api.py`, `static/UI/` | `test_routes_api.py`; manual browser/audio smoke |

## Việc duy trì đặc tả

1. Với mỗi PR/tính năng, thêm acceptance criteria cụ thể vào story/functional spec.
2. Giữ API/WebSocket inventory đồng bộ với endpoint và frontend.
3. Khi schema đổi, ghi migration và tương thích dữ liệu cũ trong `05-data-specification.md`.
4. Ghi những yêu cầu chưa thể kiểm thử tự động thành manual checks; không đánh dấu “đã đạt” nếu chưa chạy.
5. Nếu behavior hiện hành khác tài liệu, kiểm tra test/source trước, rồi quyết định cập nhật implementation hay spec theo yêu cầu đã xác nhận.
