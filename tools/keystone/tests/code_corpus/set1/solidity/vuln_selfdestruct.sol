// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

contract Disposable {
    function kill() external {
        selfdestruct(payable(msg.sender));
    }
}
