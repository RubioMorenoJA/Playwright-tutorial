"""File to create or manage exceptions."""

import traceback


def raise_runtime_error(exception: Exception) -> None:
    raise RuntimeError(
                    f"""
                    Error getting config file:
                    - Exception: {type(exception).__name__}.
                    - Arguments: \n\t{exception.args}.
                    - Traceback: \n\t{traceback.format_exception(exception)}
                    """,
                )
