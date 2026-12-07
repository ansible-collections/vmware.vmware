from __future__ import absolute_import, division, print_function
__metaclass__ = type

from unittest import mock

import pytest

from ansible_collections.vmware.vmware.plugins.module_utils._vsphere_tasks import (
    TaskError,
    VmQuestionHandler,
    RunningTaskMonitor,
)
from ...common.vmware_object_mocks import MockVsphereTask

from pyVmomi import vim

TASKS_MODULE = 'ansible_collections.vmware.vmware.plugins.module_utils._vsphere_tasks'


def _mock_vm_with_question(question_id="0", message_id="msg.uuid.altered",
                           choices=None):
    """
    Build a VM mock whose runtime reports a pending question, matching the
    pyVmomi shape used by VmQuestionHandler (message.id, choice.choiceInfo
    with label/key, question.id and question.text).
    """
    if choices is None:
        choices = {"button.uuid.copiedTheVM": "0", "button.uuid.movedTheVM": "1"}

    vm = mock.Mock()
    message = mock.Mock()
    message.id = message_id

    choice_infos = []
    for label, key in choices.items():
        choice = mock.Mock()
        choice.label = label
        choice.key = key
        choice_infos.append(choice)

    vm.runtime.question.id = question_id
    vm.runtime.question.text = "Question text"
    vm.runtime.question.message = [message]
    vm.runtime.question.choice.choiceInfo = choice_infos
    return vm


class TestVmQuestionHandler():

    def test_no_question_with_answers_is_noop(self):
        """
        Regression: supplying answers while no question is pending must not
        raise (previously dereferenced runtime.question and raised
        AttributeError, killing the module before it could answer).
        """
        vm = mock.Mock()
        vm.runtime.question = None
        answers = [{"question": "msg.uuid.altered", "response": "button.uuid.movedTheVM"}]

        handler = VmQuestionHandler(vm=vm, answers=answers)
        handler.handle_vm_questions()

        vm.AnswerVM.assert_not_called()

    def test_no_question_without_answers_is_noop(self):
        vm = mock.Mock()
        vm.runtime.question = None

        handler = VmQuestionHandler(vm=vm, answers=None)
        handler.handle_vm_questions()

        vm.AnswerVM.assert_not_called()

    def test_question_without_answers_raises(self):
        vm = _mock_vm_with_question()

        handler = VmQuestionHandler(vm=vm, answers=None)
        with pytest.raises(TaskError):
            handler.handle_vm_questions()

        vm.AnswerVM.assert_not_called()

    def test_question_with_answers_is_answered(self):
        vm = _mock_vm_with_question()
        answers = [{"question": "msg.uuid.altered", "response": "button.uuid.movedTheVM"}]

        handler = VmQuestionHandler(vm=vm, answers=answers)
        handler.handle_vm_questions()

        vm.AnswerVM.assert_called_once_with("0", "1")

    def test_question_with_unknown_answer_raises(self):
        vm = _mock_vm_with_question()
        answers = [{"question": "msg.uuid.altered", "response": "does.not.exist"}]

        handler = VmQuestionHandler(vm=vm, answers=answers)
        with pytest.raises(TaskError):
            handler.handle_vm_questions()

        vm.AnswerVM.assert_not_called()


class TestRunningTaskMonitor():

    def test_success(self):
        task = MockVsphereTask()

        success, result = RunningTaskMonitor(task).wait_for_completion()
        assert success is True
        assert result['result'] == 'result'
        assert result['state'] == vim.TaskInfo.State.success

    @pytest.mark.parametrize("timeout, elapsed_times, expected_sleeps", [
        # timeout defaults to 3600 when not set
        (None, [0, 3599, 3600], 1),
        # explicit timeout is respected
        (10, [0, 9, 10], 1),
        (10, [0, 10], 0),
    ])
    def test_timeout(self, timeout, elapsed_times, expected_sleeps):
        task = MockVsphereTask()
        task.info.state = vim.TaskInfo.State.running

        with mock.patch(TASKS_MODULE + '.time') as mock_time:
            mock_time.time.side_effect = elapsed_times
            with pytest.raises(TaskError, match='Timeout'):
                RunningTaskMonitor(task).wait_for_completion(timeout=timeout)

        assert mock_time.sleep.call_count == expected_sleeps

    def test_task_error(self):
        task = MockVsphereTask()
        task.info.state = vim.TaskInfo.State.error
        task.info.error = vim.fault.InvalidLogin(msg='bad login')

        with pytest.raises(TaskError, match='bad login') as e:
            RunningTaskMonitor(task).wait_for_completion()

        assert e.value.parent_error is task.info.error
